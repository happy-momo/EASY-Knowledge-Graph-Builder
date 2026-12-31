# 前端 UX 增强 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按 spec（交互反馈/审核筛选/图谱预览与导出/失败汇总）逐页增强 Streamlit 前端。

**Architecture:** 在现有 7 步向导架构内逐模块增强：错误文案公共化 → 审核面板筛选与确认态 → 完成页导出与 pyvis 图谱预览 → 抽取失败汇总。每个任务独立可测、独立提交。

**Tech Stack:** Streamlit 1.61.1（已装，`st.pills`/`st.toast`/`st.dataframe` 可用）, pyvis 0.3.2（已装）, neo4j 5.x driver, pytest

**Spec:** `docs/superpowers/specs/2026-12-30-frontend-ux-enhancement-design.md`

## Global Constraints

- 不引入 pyvis 以外的新依赖
- 保留现有设计系统（`styles/main.css` 设计令牌），所有 HTML 用 `var(--...)` 令牌
- 所有用户可见文案为简体中文
- 所有动态 HTML 内容必须 `html_escape` 转义（防注入）
- 测试隔离：conftest.py 已自动重定向存储到 tmp_path，测试不得读写真实 `.data/`
- Streamlit 组件内禁止在模块级调用 `st.*`（session_state 需在函数内访问）
- `st.pills` 单选（Streamlit ≥1.40）；toast 只用于轻反馈，不替代错误提示（错误仍用 `st.error` + 技术详情折叠）

---

### Task 1: 错误文案公共模块 `utils/error_messages.py`

**Files:**
- Create: `utils/error_messages.py`
- Modify: `app.py`（删除 `_ERROR_MAP`/`_friendly_error`/`_show_error`，改为导入）
- Test: `tests/test_new_features.py`（追加）

**Interfaces:**
- Produces: `friendly_error(error: str) -> str`、`show_error(friendly_message: str, technical_detail=None)`（模块级函数，后续 Task 4/6 消费）

- [ ] **Step 1: 写失败测试**（追加到 `tests/test_new_features.py`）

```python
class TestErrorMessages:
    """Task 1: 错误文案公共模块"""

    def test_friendly_error_known_keyword(self):
        from utils.error_messages import friendly_error
        assert "API Key" in friendly_error("Authentication failed at endpoint")

    def test_friendly_error_unknown_returns_generic(self):
        from utils.error_messages import friendly_error
        assert friendly_error("weird failure xyz") == "操作执行出错，请检查配置和网络连接后重试"

    def test_friendly_error_case_insensitive(self):
        from utils.error_messages import friendly_error
        assert "网络" in friendly_error("connectionerror: refused")
```

- [ ] **Step 2: 运行确认失败**

Run: `pytest tests/test_new_features.py::TestErrorMessages -v`
Expected: FAIL（ModuleNotFoundError: utils.error_messages）

- [ ] **Step 3: 实现**（创建 `utils/error_messages.py`，内容从 `app.py:82-118` 迁移，函数名去下划线）

```python
"""
用户友好的错误文案映射

供 app.py 与各组件共用，避免循环导入。
"""

import streamlit as st

# 常见错误关键词 → 用户友好提示
_ERROR_MAP = [
    ("ConnectionError", "无法连接到服务器，请检查网络连接和 API 地址是否正确"),
    ("Timeout", "连接超时，请检查网络状态或增大超时时间"),
    ("RateLimit", "请求频率超限，请稍后重试"),
    ("Authentication", "认证失败，请检查 API Key 是否正确"),
    ("Unauthorized", "认证失败，请检查 API Key 是否正确"),
    ("401", "认证失败，请检查 API Key 是否正确"),
    ("403", "权限不足，请检查 API Key 是否有对应权限"),
    ("404", "接口地址不存在，请检查 API 端点 URL"),
    ("Neo4j", "数据库连接失败，请检查 Neo4j 地址、用户名和密码"),
    ("SSL", "SSL 连接失败，请检查网络环境或联系服务商"),
    ("DNS", "DNS 解析失败，请检查网络连接"),
    ("YAML", "配置格式错误，请检查 YAML 语法"),
    ("JSONDecode", "数据解析失败，请检查 LLM 返回格式"),
]


def friendly_error(error) -> str:
    """将技术错误信息映射为友好提示"""
    for keyword, friendly in _ERROR_MAP:
        if keyword.lower() in str(error).lower():
            return friendly
    return "操作执行出错，请检查配置和网络连接后重试"


def show_error(friendly_message: str, technical_detail=None):
    """
    显示友好错误消息 + 可折叠的技术详情

    Args:
        friendly_message: 用户友好的错误描述
        technical_detail: 原始技术错误信息（在折叠区域中显示）
    """
    st.error(friendly_message)
    if technical_detail:
        with st.expander("查看技术详情"):
            st.code(str(technical_detail), language="text")
```

- [ ] **Step 4: 修改 `app.py`** — 删除第 79-118 行（`_ERROR_MAP` 定义、`_friendly_error`、`_show_error`），在导入区加入：

```python
from utils.error_messages import friendly_error as _friendly_error, show_error as _show_error
```

（用 `as` 别名保持 app.py 内其余调用点零改动）

- [ ] **Step 5: 运行测试确认通过 + 回归**

Run: `pytest tests/test_new_features.py::TestErrorMessages tests/ -v`
Expected: 全部 PASS

- [ ] **Step 6: Commit**

```bash
git add utils/error_messages.py app.py tests/test_new_features.py
git commit -m "refactor: 错误文案映射提取到 utils/error_messages 公共模块"
```

---

### Task 2: ProgressTracker 失败分块查询 `get_failed_chunks()`

**Files:**
- Modify: `utils/progress_tracker.py`（`get_statistics` 之后新增方法）
- Test: `tests/test_new_features.py`（追加）

**Interfaces:**
- Produces: `progress_tracker.get_failed_chunks() -> List[Dict]`，每项 `{'file_name': str, 'chunk_index': int, 'error': str}`（Task 6 消费）

- [ ] **Step 1: 写失败测试**

```python
class TestFailedChunks:
    """Task 2: 失败分块查询"""

    def test_get_failed_chunks_empty(self):
        from utils.progress_tracker import progress_tracker
        progress_tracker.reset()
        assert progress_tracker.get_failed_chunks() == []

    def test_get_failed_chunks_returns_errors(self):
        from utils.progress_tracker import progress_tracker
        progress_tracker.reset()
        progress_tracker.start(total_files=1, total_chunks=3)
        progress_tracker.update_chunk_start(0, "a.txt", "f1")
        progress_tracker.update_chunk_error(0, "Timeout")
        progress_tracker.update_chunk_start(1, "a.txt", "f1")
        progress_tracker.update_chunk_complete(1, [], 0)

        failed = progress_tracker.get_failed_chunks()
        assert len(failed) == 1
        assert failed[0]['chunk_index'] == 0
        assert failed[0]['file_name'] == "a.txt"
        assert failed[0]['error'] == "Timeout"

    def test_get_failed_chunks_ignores_completed(self):
        from utils.progress_tracker import progress_tracker
        progress_tracker.reset()
        progress_tracker.start(total_files=1, total_chunks=1)
        progress_tracker.update_chunk_start(0, "b.txt", "f2")
        progress_tracker.update_chunk_complete(0, [], 0)
        assert progress_tracker.get_failed_chunks() == []
```

- [ ] **Step 2: 运行确认失败**

Run: `pytest tests/test_new_features.py::TestFailedChunks -v`
Expected: FAIL（AttributeError: get_failed_chunks）

- [ ] **Step 3: 实现**（`utils/progress_tracker.py`，加在 `get_statistics` 前面）

```python
    def get_failed_chunks(self) -> List[Dict]:
        """获取抽取失败的分块明细

        Returns:
            [{'file_name': str, 'chunk_index': int, 'error': str}, ...]
        """
        return [
            {
                'file_name': cp.get('file_name', '未知文件'),
                'chunk_index': cp['chunk_index'],
                'error': cp.get('error_message') or '未知错误',
            }
            for cp in self._progress.chunk_progress
            if cp['status'] == 'error'
        ]
```

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/test_new_features.py::TestFailedChunks -v`
Expected: PASS（3 个）

- [ ] **Step 5: Commit**

```bash
git add utils/progress_tracker.py tests/test_new_features.py
git commit -m "feat: ProgressTracker 新增 get_failed_chunks 失败分块明细查询"
```

---

### Task 3: 导出工具 `utils/triple_exporter.py`

**Files:**
- Create: `utils/triple_exporter.py`
- Test: `tests/test_new_features.py`（追加）

**Interfaces:**
- Consumes: 三元组 dict 格式 `{head, head_type, head_properties, relation, tail, tail_type, tail_properties}`（progress_tracker / review_state 已有格式）
- Produces: `export_csv(triples: List[Dict]) -> bytes`（含 UTF-8 BOM）、`export_json(triples: List[Dict]) -> bytes`、`export_filename(ext: str) -> str`（`kg_triples_YYYYMMDD_HHMM.ext`）

- [ ] **Step 1: 写失败测试**

```python
class TestTripleExporter:
    """Task 3: 三元组导出"""

    SAMPLE = [
        {
            'head': '张三', 'head_type': 'Person',
            'head_properties': {'age': '30'},
            'relation': 'worksAt',
            'tail': 'Acme', 'tail_type': 'Organization',
            'tail_properties': {},
        },
        {
            'head': '李四', 'head_type': 'Person',
            'head_properties': {},
            'relation': 'livesIn',
            'tail': '北京', 'tail_type': 'Location',
            'tail_properties': {'country': '中国'},
        },
    ]

    def test_export_csv_has_bom_and_header(self):
        from utils.triple_exporter import export_csv
        data = export_csv(self.SAMPLE)
        assert data.startswith(b'\xef\xbb\xbf')  # UTF-8 BOM
        text = data.decode('utf-8-sig')
        assert text.splitlines()[0] == 'head,head_type,head_properties,relation,tail,tail_type,tail_properties'
        assert '张三' in text

    def test_export_csv_properties_as_json(self):
        from utils.triple_exporter import export_csv
        import csv, io
        text = export_csv(self.SAMPLE).decode('utf-8-sig')
        rows = list(csv.DictReader(io.StringIO(text)))
        assert rows[0]['head_properties'] == '{"age": "30"}'
        assert rows[1]['head_properties'] == ''

    def test_export_json_roundtrip(self):
        from utils.triple_exporter import export_json
        import json
        data = json.loads(export_json(self.SAMPLE).decode('utf-8'))
        assert data == self.SAMPLE

    def test_export_empty(self):
        from utils.triple_exporter import export_csv, export_json
        assert b'' != export_csv([])  # 仍有表头
        assert export_json([]) == b'[]'

    def test_export_filename_format(self):
        from utils.triple_exporter import export_filename
        import re
        assert re.fullmatch(r'kg_triples_\d{8}_\d{4}\.csv', export_filename('csv'))
        assert re.fullmatch(r'kg_triples_\d{8}_\d{4}\.json', export_filename('json'))
```

- [ ] **Step 2: 运行确认失败**

Run: `pytest tests/test_new_features.py::TestTripleExporter -v`
Expected: FAIL（ModuleNotFoundError）

- [ ] **Step 3: 实现**（创建 `utils/triple_exporter.py`）

```python
"""
三元组导出工具（CSV / JSON）

CSV 使用 UTF-8 BOM 保证 Excel 打开中文不乱码；
属性列序列化为 JSON 字符串以保留嵌套结构。
"""

import json
import csv
import io
from typing import Dict, List
from datetime import datetime

CSV_COLUMNS = ['head', 'head_type', 'head_properties', 'relation',
               'tail', 'tail_type', 'tail_properties']


def export_csv(triples: List[Dict]) -> bytes:
    """导出为 CSV bytes（UTF-8 BOM）"""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, extrasaction='ignore')
    writer.writeheader()
    for t in triples:
        row = {k: t.get(k, '') for k in CSV_COLUMNS}
        for prop_key in ('head_properties', 'tail_properties'):
            props = row[prop_key]
            row[prop_key] = json.dumps(props, ensure_ascii=False) if props else ''
        writer.writerow(row)
    return buf.getvalue().encode('utf-8-sig')


def export_json(triples: List[Dict]) -> bytes:
    """导出为完整结构 JSON bytes"""
    return json.dumps(triples, ensure_ascii=False, indent=2).encode('utf-8')


def export_filename(ext: str) -> str:
    """生成带时间戳的文件名 kg_triples_YYYYMMDD_HHMM.ext"""
    stamp = datetime.now().strftime('%Y%m%d_%H%M')
    return f"kg_triples_{stamp}.{ext}"
```

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/test_new_features.py::TestTripleExporter -v`
Expected: PASS（5 个）

- [ ] **Step 5: Commit**

```bash
git add utils/triple_exporter.py tests/test_new_features.py
git commit -m "feat: 三元组 CSV/JSON 导出工具（UTF-8 BOM、时间戳文件名）"
```

---

### Task 4: Neo4jManager `fetch_graph(limit)` 图数据读取

**Files:**
- Modify: `utils/neo4j_manager.py`（`get_statistics` 之后新增）
- Test: `tests/test_new_features.py`（追加，mock driver）

**Interfaces:**
- Produces: `Neo4jManager.fetch_graph(limit: int = 200) -> Dict`，成功返回 `{'nodes': [{'id': str, 'label': str, 'properties': dict}], 'edges': [{'source': str, 'target': str, 'relation': str}]}`，失败返回 `{'nodes': [], 'edges': []}`（Task 6 消费；空结果与失败同形，由调用方 UI 区分提示）

- [ ] **Step 1: 写失败测试**（mock neo4j driver）

```python
class TestFetchGraph:
    """Task 4: fetch_graph 图数据读取（mock driver）"""

    def _make_manager_with_mock(self, monkeypatch):
        from utils.neo4j_manager import Neo4jManager
        mgr = Neo4jManager("bolt://x", "neo4j", "pw")
        mgr._driver = object()  # 绕过 connect()

        fake_records = [
            {
                'head_id': '1', 'head_label': 'Person',
                'head_props': {'name': '张三'},
                'rel': 'worksAt',
                'tail_id': '2', 'tail_label': 'Organization',
                'tail_props': {'name': 'Acme'},
            },
        ]

        class FakeResult:
            def __iter__(self):
                return iter(fake_records)

        class FakeSession:
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False
            def run(self, query, **params):
                assert 'LIMIT' in query or 'limit' in query.lower()
                assert params.get('limit') == 200
                return FakeResult()

        class FakeDriver:
            def session(self):
                return FakeSession()

        mgr._driver = FakeDriver()
        return mgr

    def test_fetch_graph_returns_nodes_and_edges(self, monkeypatch):
        mgr = self._make_manager_with_mock(monkeypatch)
        result = mgr.fetch_graph(limit=200)
        assert len(result['nodes']) == 2
        assert {'id': '1', 'label': 'Person', 'properties': {'name': '张三'}} in result['nodes']
        assert result['edges'] == [{'source': '1', 'target': '2', 'relation': 'worksAt'}]

    def test_fetch_graph_failure_returns_empty(self):
        from utils.neo4j_manager import Neo4jManager
        mgr = Neo4jManager("bolt://x", "neo4j", "pw")
        mgr._driver = None  # connect() 会失败（假 URI），连接失败路径
        result = mgr.fetch_graph()
        assert result == {'nodes': [], 'edges': []}
```

注意：`fetch_graph` 失败路径测试依赖 `connect()` 对无效 URI 返回 False —— 无需真实网络（`bolt://x` 不是合法 URI，driver 构造即抛异常，被 `connect()` 捕获返回 False）。若环境差异导致该测试不稳定，改为把 `mgr._driver` 设为一个 `session()` 时抛 `Exception` 的 Fake，并 monkeypatch `connect` 返回 True。

- [ ] **Step 2: 运行确认失败**

Run: `pytest tests/test_new_features.py::TestFetchGraph -v`
Expected: FAIL（AttributeError: fetch_graph）

- [ ] **Step 3: 实现**（`utils/neo4j_manager.py`，加在 `get_statistics` 之后）

```python
    def fetch_graph(self, limit: int = 200) -> Dict:
        """
        读取图数据用于前端可视化预览

        Args:
            limit: 最多读取的关系数（节点随边一并返回）

        Returns:
            {'nodes': [{'id', 'label', 'properties'}],
             'edges': [{'source', 'target', 'relation'}]}
            失败或空库返回 {'nodes': [], 'edges': []}
        """
        if not self._driver:
            if not self.connect():
                return {'nodes': [], 'edges': []}
        try:
            nodes: Dict[str, Dict] = {}
            edges: List[Dict] = []
            with self._driver.session() as session:
                result = session.run(
                    "MATCH (n)-[r]->(m) "
                    "RETURN elementId(n) AS head_id, labels(n)[0] AS head_label, "
                    "properties(n) AS head_props, type(r) AS rel, "
                    "elementId(m) AS tail_id, labels(m)[0] AS tail_label, "
                    "properties(m) AS tail_props "
                    "LIMIT $limit",
                    limit=limit,
                )
                for record in result:
                    for nid, label, props in (
                        (record['head_id'], record['head_label'], record['head_props']),
                        (record['tail_id'], record['tail_label'], record['tail_props']),
                    ):
                        if nid not in nodes:
                            nodes[nid] = {'id': nid, 'label': label or 'Unknown',
                                          'properties': dict(props or {})}
                    edges.append({
                        'source': record['head_id'],
                        'target': record['tail_id'],
                        'relation': record['rel'],
                    })
            return {'nodes': list(nodes.values()), 'edges': edges}
        except Exception as e:
            logger.error(f"读取图数据失败: {e}")
            return {'nodes': [], 'edges': []}
```

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/test_new_features.py::TestFetchGraph -v`
Expected: PASS（2 个）

- [ ] **Step 5: Commit**

```bash
git add utils/neo4j_manager.py tests/test_new_features.py
git commit -m "feat: Neo4jManager.fetch_graph 读取图数据供前端可视化"
```

---

### Task 5: 审核面板 — 筛选 / 搜索 / 确认态 / toast / 空状态

**Files:**
- Modify: `components/review_panel.py`
- Test: `tests/test_new_features.py`（追加 — 只测纯逻辑 `get_filtered_indices`；UI 部分由用户流程测试覆盖）

**Interfaces:**
- Consumes: `TripleReviewState`（本文件已有）
- Produces:
  - `TripleReviewState.get_filtered_indices(status_filter: str, keyword: str) -> List[int]`
  - `render_confirm_button(label: str, confirm_label: str, key: str, confirm_window: float = 3.0, **kwargs) -> bool`（确认态按钮，文件导入页 Task 7 也用）

- [ ] **Step 1: 写失败测试**

```python
class TestReviewFilter:
    """Task 5: 审核筛选逻辑"""

    def _make_state(self):
        from components.review_panel import init_review_state
        triples = [
            {'head': '张三', 'head_type': 'Person', 'relation': 'worksAt',
             'tail': 'Acme', 'tail_type': 'Organization'},
            {'head': '李四', 'head_type': 'Person', 'relation': 'livesIn',
             'tail': '北京', 'tail_type': 'Location'},
            {'head': '王五', 'head_type': 'Person', 'relation': 'worksAt',
             'tail': 'Globex', 'tail_type': 'Organization'},
        ]
        state = init_review_state(triples)
        state.review_status[1] = 'confirmed'
        state.review_status[2] = 'deleted'
        return state

    def test_filter_all(self):
        state = self._make_state()
        assert state.get_filtered_indices('全部', '') == [0, 1, 2]

    def test_filter_pending_only(self):
        state = self._make_state()
        assert state.get_filtered_indices('待审核', '') == [0]

    def test_filter_deleted_only(self):
        state = self._make_state()
        assert state.get_filtered_indices('已删除', '') == [2]

    def test_keyword_matches_head_tail_relation(self):
        state = self._make_state()
        assert state.get_filtered_indices('全部', '李四') == [1]
        assert state.get_filtered_indices('全部', '北京') == [1]
        assert state.get_filtered_indices('全部', 'worksAt') == [0, 2]

    def test_keyword_case_insensitive(self):
        state = self._make_state()
        assert state.get_filtered_indices('全部', 'worksat') == [0, 2]

    def test_combined_filter_no_result(self):
        state = self._make_state()
        assert state.get_filtered_indices('待审核', '李四') == []
```

- [ ] **Step 2: 运行确认失败**

Run: `pytest tests/test_new_features.py::TestReviewFilter -v`
Expected: FAIL（AttributeError: get_filtered_indices）

- [ ] **Step 3: 实现**

3a. `TripleReviewState` 类内（`get_triples_to_save` 之后）新增方法：

```python
    def get_filtered_indices(self, status_filter: str, keyword: str) -> List[int]:
        """按状态和关键词筛选三元组，返回原始索引列表

        Args:
            status_filter: '全部' | '待审核' | '已确认' | '已编辑' | '已删除'
            keyword: 匹配头实体名/尾实体名/关系类型的子串（不区分大小写）

        Returns:
            筛选后的原始索引列表（保持升序）
        """
        status_key = {'全部': None, '待审核': 'pending', '已确认': 'confirmed',
                      '已编辑': 'edited', '已删除': 'deleted'}.get(status_filter)
        kw = keyword.strip().lower()
        result = []
        for i in range(len(self.triples)):
            status = self.review_status.get(i, 'pending')
            if status_key is not None and status != status_key:
                continue
            if kw:
                t = self.triples[i]
                haystack = (str(t.get('head', '')) + ' ' + str(t.get('tail', '')) + ' '
                            + str(t.get('relation', ''))).lower()
                if kw not in haystack:
                    continue
            result.append(i)
        return result
```

3b. 文件顶部（`from components.icons import icon` 之后）新增确认态按钮（供本文件与 file_import 共用）：

```python
import time as _time


def render_confirm_button(label: str, confirm_label: str, key: str,
                          confirm_window: float = 3.0, **kwargs) -> bool:
    """危险操作二次确认按钮（确认态 3 秒无操作自动复位）

    第一次点击进入确认态（显示 confirm_label，红色边框提示），
    确认态内再点击才返回 True。

    Args:
        label: 常态按钮文案
        confirm_label: 确认态按钮文案（如"确认清空所有文件？"）
        key: session_state 键前缀
        confirm_window: 确认态有效期（秒）
        **kwargs: 透传给 st.button（如 use_container_width、help）

    Returns:
        True 表示用户已二次确认，调用方执行危险操作
    """
    confirm_key = f"{key}_confirming_at"
    confirming_at = st.session_state.get(confirm_key, 0)
    if confirming_at and (_time.time() - confirming_at > confirm_window):
        st.session_state.pop(confirm_key, None)
        confirming_at = 0

    clicked = st.button(
        confirm_label if confirming_at else label,
        key=key,
        type="primary" if confirming_at else "secondary",
        **kwargs
    )
    if clicked:
        if confirming_at:
            st.session_state.pop(confirm_key, None)
            return True
        st.session_state[confirm_key] = _time.time()
    return False
```

3c. `render_review_panel` 改造（统计与分页之间插入筛选区，渲染循环改用筛选索引）。将现有分页前的代码段替换为：

```python
    # ---- 筛选与搜索 ----
    col_f1, col_f2 = st.columns([1, 2])
    with col_f1:
        status_filter = st.pills(
            "状态筛选", ["全部", "待审核", "已确认", "已编辑", "已删除"],
            key="review_status_filter", default="全部",
        )
    with col_f2:
        keyword = st.text_input(
            "搜索", placeholder="搜索实体名或关系类型...",
            key="review_search", label_visibility="collapsed"
        )

    filtered_indices = review_state.get_filtered_indices(status_filter, keyword)
    total_pages = max(1, (len(filtered_indices) - 1) // review_state.page_size + 1)

    # 筛选变化时页码越界则回到第 1 页
    if review_state.current_page >= total_pages:
        review_state.current_page = 0

    if not filtered_indices:
        if len(review_state.triples) == 0:
            st.info("没有需要审核的三元组")
        else:
            st.warning("没有符合筛选条件的三元组")
            if st.button("重置筛选", key="review_reset_filter"):
                st.session_state['review_status_filter'] = '全部'
                st.session_state['review_search'] = ''
                st.rerun()
        st.markdown("---")
        return render_quick_actions(review_state)
```

其后的分页列与卡片循环改为基于 `filtered_indices`：

```python
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("上一页", disabled=review_state.current_page == 0):
            review_state.current_page -= 1
            return ('prev_page', None)
    with col2:
        st.markdown(
            f'<div style="text-align: center; color: var(--text-secondary);">'
            f'第 {review_state.current_page + 1}/{total_pages} 页'
            f'（共 {len(filtered_indices)} 条）</div>',
            unsafe_allow_html=True
        )
    with col3:
        if st.button("下一页", disabled=review_state.current_page >= total_pages - 1):
            review_state.current_page += 1
            return ('next_page', None)

    st.markdown("---")

    start_idx = review_state.current_page * review_state.page_size
    end_idx = min(start_idx + review_state.page_size, len(filtered_indices))

    for idx in filtered_indices[start_idx:end_idx]:
        triple = review_state.triples[idx]
        edited_triple = review_state.edited_triples.get(idx)
        status = review_state.review_status.get(idx, 'pending')

        action = render_triple_card(idx, triple, edited_triple, status)

        if action == 'edit':
            st.session_state['review_editing_idx'] = idx
            return ('edit_start', idx)
        elif action:
            return (action, idx)
```

3d. `render_quick_actions` 改造 — 全部确认/跳过审核用确认态按钮，完成审核保持：

```python
def render_quick_actions(review_state: TripleReviewState) -> Tuple[str, Optional[int]]:
    """渲染快捷操作（批量操作带二次确认）"""

    st.markdown("#### 快捷操作")

    col1, col2, col3 = st.columns(3)

    with col1:
        pending_n = review_state.pending_count
        if render_confirm_button(
            "全部确认",
            f"确认全部 {pending_n} 条待审核？",
            key="confirm_all",
            use_container_width=True,
            disabled=pending_n == 0,
            help="将所有待审核三元组标记为已确认",
        ):
            return ('confirm_all', None)

    with col2:
        if render_confirm_button(
            "跳过审核",
            "跳过审核并采用全部原始结果？",
            key="skip_review",
            use_container_width=True,
            help="直接使用原始抽取结果，不进行修改",
        ):
            return ('skip_review', None)

    with col3:
        if st.button("完成审核", key="complete_review", type="primary",
                     use_container_width=True,
                     disabled=review_state.total_to_save == 0):
            return ('complete', None)

    return ('', None)
```

3e. 单条操作 toast（`render_review_panel` 返回的动作由 app.py 处理，toast 加在 app.py 的动作分支里 — 见 Task 6 Step 3b）。

- [ ] **Step 4: 运行测试确认通过**

Run: `pytest tests/test_new_features.py::TestReviewFilter tests/ -v`
Expected: 全部 PASS

- [ ] **Step 5: Commit**

```bash
git add components/review_panel.py tests/test_new_features.py
git commit -m "feat: 审核面板状态筛选/搜索/危险操作二次确认/空状态引导"
```

---

### Task 6: app.py 集成 — toast 反馈 + 失败分块汇总表

**Files:**
- Modify: `app.py`

**Interfaces:**
- Consumes: Task 1 `friendly_error`/`show_error`、Task 2 `progress_tracker.get_failed_chunks()`

（`import pandas as pd` 加入 app.py 顶部导入区，与现有 `import json`/`import time` 同级）

- [ ] **Step 1: 写失败测试**（纯逻辑部分——失败汇总由 Task 2 测试覆盖数据源，此处只集成 UI，无需新单测；跳过 TDD 步骤直接实现并在 Task 8 用户流程测试验证）

- [ ] **Step 2: 实现 toast 反馈**（`render_review_step` 中各动作分支，`st.rerun()` 前加 toast）

`confirm` 分支改为：

```python
    # 单条确认/删除
    elif action in ('confirm', 'delete') and idx is not None:
        apply_review_action(review_state, action, idx)
        save_review_state(review_state)
        verb = "已确认" if action == 'confirm' else "已删除"
        st.toast(f"{verb} 三元组 #{idx + 1}")
        st.rerun()
```

`edit_save` 分支的 `save_review_state(review_state)` 之后加：

```python
        st.toast(f"已更新 三元组 #{idx + 1}")
```

批量分支改为：

```python
    # 批量操作（立即刷新统计）
    elif action in ('confirm_all', 'skip_review'):
        n = review_state.pending_count
        apply_review_action(review_state, action, None)
        save_review_state(review_state)
        st.toast(f"已确认 {n} 条三元组")
        st.rerun()
```

- [ ] **Step 3: 实现失败分块汇总表**（`start_extraction_process` 中，替换现有 `if chunk_errors or write_failures:` 的 warning 块）

```python
            # 部分失败友好提示（不阻断，已成功处理的部分仍可用）
            if chunk_errors or write_failures:
                parts = []
                if chunk_errors:
                    parts.append(f"{chunk_errors} 个分块抽取失败")
                if write_failures:
                    parts.append(f"{write_failures} 个分块写入数据库失败")
                st.warning("部分分块处理失败：" + "，".join(parts) + "，已跳过；其余分块已成功处理。")

                failed_rows = progress_tracker.get_failed_chunks()
                if failed_rows:
                    st.markdown("**失败分块明细：**")
                    st.dataframe(
                        pd.DataFrame([{
                            "文件": r['file_name'],
                            "分块": r['chunk_index'] + 1,
                            "错误原因": (r['error'][:100] + '…') if len(r['error']) > 100 else r['error'],
                        } for r in failed_rows]),
                        use_container_width=True,
                        hide_index=True,
                    )
                if chunk_errors and p.completed_chunks == 0:
                    st.info("所有分块均抽取失败。建议：检查 API Key 是否有效、模型名称是否正确、"
                            "或换用更稳定的模型后点击「重新开始」。")
```

- [ ] **Step 4: 全量回归**

Run: `pytest tests/ -v`
Expected: 全部 PASS

- [ ] **Step 5: Commit**

```bash
git add app.py
git commit -m "feat: 审核操作 toast 轻反馈 + 抽取失败分块汇总表"
```

---

### Task 7: 文件导入页「清空全部」二次确认

**Files:**
- Modify: `components/file_import.py`（`render_file_list` 中清空按钮）

**Interfaces:**
- Consumes: Task 5 `render_confirm_button`（从 `components.review_panel` 导入）

- [ ] **Step 1: 实现**（替换现有清空按钮块）

```python
from components.review_panel import render_confirm_button
```

`render_file_list` 中：

```python
    col_title, col_clear = st.columns([3, 1])
    with col_title:
        st.markdown(f'<h4 style="color: var(--text-primary); margin: 0.5rem 0;">已导入文件 ({len(files)}个)</h4>', unsafe_allow_html=True)
    with col_clear:
        if render_confirm_button("清空全部", "确认清空所有文件？", key="clear_all"):
            file_manager.clear_all()
            st.toast("已清空所有文件")
            st.rerun()
```

- [ ] **Step 2: 全量回归**

Run: `pytest tests/ -v`
Expected: 全部 PASS

- [ ] **Step 3: Commit**

```bash
git add components/file_import.py
git commit -m "feat: 文件导入页清空全部二次确认"
```

---

### Task 8: 完成页 — 图谱预览组件 + 导出下载 + 空统计引导

**Files:**
- Create: `components/graph_preview.py`
- Modify: `components/process_display.py`（`render_completion_page`）
- Modify: `components/__init__.py`（导出 `render_graph_preview`）
- Modify: `requirements.txt`（+ pyvis）
- Test: `tests/test_new_features.py`（追加）

**Interfaces:**
- Consumes: Task 4 `Neo4jManager.fetch_graph(limit)`、Task 3 `export_csv/export_json/export_filename`、Task 1 `friendly_error`
- Produces: `render_graph_preview(graph_data: Dict) -> None`（渲染 pyvis HTML）

- [ ] **Step 1: 安装 pyvis**

```bash
pip install pyvis
```

并加入 `requirements.txt`（`# 工具库` 段）：

```
pyvis>=0.3.2          # 完成页图谱可视化预览
```

- [ ] **Step 2: 写失败测试**

```python
class TestGraphPreview:
    """Task 8: 图谱预览纯逻辑"""

    def test_build_pyvis_html_basic(self):
        from components.graph_preview import build_pyvis_html
        graph_data = {
            'nodes': [
                {'id': '1', 'label': 'Person', 'properties': {'name': '张三'}},
                {'id': '2', 'label': 'Person', 'properties': {'name': '李四'}},
            ],
            'edges': [{'source': '1', 'target': '2', 'relation': 'knows'}],
        }
        html = build_pyvis_html(graph_data, height="500px")
        assert isinstance(html, str)
        assert '<html' in html.lower()
        assert 'vis-network' in html or 'vis.js' in html

    def test_build_pyvis_html_node_title_uses_name(self):
        from components.graph_preview import build_pyvis_html
        graph_data = {
            'nodes': [{'id': '1', 'label': 'Person', 'properties': {'name': '张三'}}],
            'edges': [],
        }
        html = build_pyvis_html(graph_data, height="500px")
        assert '张三' in html

    def test_build_pyvis_html_dedup_edges(self):
        from components.graph_preview import build_pyvis_html
        graph_data = {
            'nodes': [{'id': '1', 'label': 'A', 'properties': {'name': 'x'}},
                      {'id': '2', 'label': 'B', 'properties': {'name': 'y'}}],
            'edges': [{'source': '1', 'target': '2', 'relation': 'knows'},
                      {'source': '1', 'target': '2', 'relation': 'knows'}],
        }
        html = build_pyvis_html(graph_data, height="500px")
        # 重复边只渲染一条
        assert html.count("knows") == 1
```

- [ ] **Step 3: 运行确认失败**

Run: `pytest tests/test_new_features.py::TestGraphPreview -v`
Expected: FAIL（ModuleNotFoundError）

- [ ] **Step 4: 实现组件**（创建 `components/graph_preview.py`）

```python
"""
完成页图谱可视化预览（pyvis 力导向图）

节点按实体类型着色，悬停显示名称/标签；
重复边去重后渲染，防止 LLM 抽取中的重复三元组撑爆画布。
"""

import html as _html
from typing import Dict

from pyvis.network import Network

# 实体类型 → 颜色（固定色板循环，与设计系统靛蓝/青色系协调）
_NODE_PALETTE = [
    "#4F46E5", "#0D9488", "#F59E0B", "#EF4444", "#8B5CF6",
    "#3B82F6", "#10B981", "#EC4899", "#6366F1", "#14B8A6",
]


def build_pyvis_html(graph_data: Dict, height: str = "500px") -> str:
    """
    构建pyvis HTML 字符串

    Args:
        graph_data: fetch_graph 返回的 {'nodes': [...], 'edges': [...]}
        height: 画布高度 CSS 值

    Returns:
        完整 HTML 字符串
    """
    net = Network(height=height, width="100%", directed=True, notebook=False)
    net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=120)

    label_colors: Dict[str, str] = {}
    for node in graph_data.get('nodes', []):
        label = node.get('label') or 'Unknown'
        if label not in label_colors:
            label_colors[label] = _NODE_PALETTE[len(label_colors) % len(_NODE_PALETTE)]
        props = node.get('properties') or {}
        title_text = _html.escape(str(props.get('name') or node.get('id', '')))
        node_text = _html.escape(title_text)
        net.add_node(
            node['id'],
            label=node_text,
            title=f"{node_text}（{label}）",
            color=label_colors[label],
            size=22,
        )

    seen_edges = set()
    for edge in graph_data.get('edges', []):
        key = (edge['source'], edge['target'], edge['relation'])
        if key in seen_edges:
            continue
        seen_edges.add(key)
        net.add_edge(edge['source'], edge['target'],
                     title=_html.escape(edge['relation']),
                     label=_html.escape(edge['relation']))

    return net.generate_html(notebook=False)


def render_graph_preview(graph_data: Dict, height: str = "500px"):
    """渲染图谱预览（内嵌 iframe）"""
    import streamlit.components.v1 as components
    html = build_pyvis_html(graph_data, height=height)
    components.html(html, height=560, scrolling=True)
```

- [ ] **Step 5: 运行测试确认通过**

Run: `pytest tests/test_new_features.py::TestGraphPreview -v`
Expected: PASS（3 个）

- [ ] **Step 6: 完成页集成**（`components/process_display.py` 的 `render_completion_page`）

文件顶部导入区加：

```python
from utils.triple_exporter import export_csv, export_json, export_filename
from utils.error_messages import friendly_error
from components.graph_preview import render_graph_preview
```

将 `render_completion_page` 中「统计卡片」之后、「操作建议」之前插入导出区 + 图谱预览区 + 空统计引导。先找到该函数中：

```python
    # 操作建议
    st.markdown("---")
```

在其**之前**插入：

```python
    # ---- 空结果排查引导 ----
    if stats.get('total_triples', 0) == 0:
        st.warning(
            "本次没有抽取到三元组。可能的原因：Schema 实体/关系定义与文档语言或内容不匹配；"
            "分块太小导致上下文不足；模型能力不足。建议调整 Schema 或更换模型后重试。"
        )

    # ---- 结果导出 ----
    st.markdown("---")
    st.markdown("<h4 style='color: var(--text-primary); margin-bottom: 0.75rem;'>导出结果</h4>",
                unsafe_allow_html=True)

    from utils.progress_tracker import progress_tracker
    from utils.file_manager import file_manager
    from utils.neo4j_manager import Neo4jManager

    all_triples = progress_tracker.get_all_triples()
    graph_for_export = None
    source_note = ""

    if all_triples:
        source_note = "数据来源：本次抽取结果"
    else:
        # 断点恢复等场景回退：从 Neo4j 读回
        config = st.session_state.get('config') or {}
        neo4j_config = config.get('neo4j') or {}
        if neo4j_config.get('password'):
            try:
                with Neo4jManager(neo4j_config['uri'], neo4j_config['user'],
                                  neo4j_config['password']) as mgr:
                    graph_for_export = mgr.fetch_graph(limit=2000)
                if graph_for_export['edges']:
                    source_note = "数据来源：Neo4j 数据库读回"
            except Exception as e:
                st.warning(f"读取数据库失败：{friendly_error(e)}")
        if not all_triples and not (graph_for_export and graph_for_export['edges']):
            source_note = "暂无可导出的数据"

    # 从 Neo4j 读回时把图数据转回三元组格式再导出
    export_triples = all_triples
    if not export_triples and graph_for_export and graph_for_export['edges']:
        node_map = {n['id']: n for n in graph_for_export['nodes']}
        export_triples = []
        for e in graph_for_export['edges']:
            src, dst = node_map.get(e['source']), node_map.get(e['target'])
            export_triples.append({
                'head': (src['properties'] or {}).get('name', e['source']) if src else e['source'],
                'head_type': src['label'] if src else 'Unknown',
                'head_properties': (src['properties'] or {}) if src else {},
                'relation': e['relation'],
                'tail': (dst['properties'] or {}).get('name', e['target']) if dst else e['target'],
                'tail_type': dst['label'] if dst else 'Unknown',
                'tail_properties': (dst['properties'] or {}) if dst else {},
            })

    if export_triples:
        st.caption(source_note)
        col_csv, col_json = st.columns(2)
        with col_csv:
            st.download_button(
                "下载 CSV", data=export_csv(export_triples),
                file_name=export_filename('csv'), mime="text/csv",
                use_container_width=True,
            )
        with col_json:
            st.download_button(
                "下载 JSON", data=export_json(export_triples),
                file_name=export_filename('json'), mime="application/json",
                use_container_width=True,
            )
    else:
        st.caption(source_note)

    # ---- 图谱预览 ----
    st.markdown("---")
    st.markdown("<h4 style='color: var(--text-primary); margin-bottom: 0.75rem;'>知识图谱预览</h4>",
                unsafe_allow_html=True)

    preview_graph = graph_for_export
    if preview_graph is None:
        config = st.session_state.get('config') or {}
        neo4j_config = config.get('neo4j') or {}
        if neo4j_config.get('password'):
            try:
                with Neo4jManager(neo4j_config['uri'], neo4j_config['user'],
                                  neo4j_config['password']) as mgr:
                    preview_graph = mgr.fetch_graph(limit=200)
            except Exception as e:
                st.warning(f"读取数据库失败：{friendly_error(e)}")

    if preview_graph and preview_graph['edges']:
        render_graph_preview(preview_graph)
        st.caption(f"共 {len(preview_graph['nodes'])} 个节点 / {len(preview_graph['edges'])} 条关系（最多显示 200 条关系，可拖拽节点、悬停查看详情）")
    elif preview_graph is not None:
        st.info("数据库中没有图数据，请先完成抽取入库。")
    else:
        st.caption("配置 Neo4j 连接后可在此预览图谱（也可访问 Neo4j Browser：http://localhost:7474）")
```

同时把「查看知识图谱」info-card 文案中的"打开 Neo4j Browser 查看生成的知识图谱"保留不变（预览已内置，但 Browser 链接仍有价值）。

- [ ] **Step 7: 更新 `components/__init__.py`** — `from .process_display import (...)` 附近加：

```python
from .graph_preview import render_graph_preview
```

并在 `__all__` 中加入 `"render_graph_preview"`。

- [ ] **Step 8: 全量回归**

Run: `pytest tests/ -v`
Expected: 全部 PASS

- [ ] **Step 9: Commit**

```bash
git add components/graph_preview.py components/process_display.py components/__init__.py requirements.txt tests/test_new_features.py
git commit -m "feat: 完成页图谱可视化预览（pyvis）+ CSV/JSON 导出 + 空结果引导"
```

---

### Task 9: 用户流程测试（手动端到端验证）

**Files:**
- 无代码变更；发现问题则修复后重跑

**Interfaces:**
- Consumes: 全部前序任务

- [ ] **Step 1: 启动应用**

```bash
cd /home/pengyuhang/git0repo/EASY-Knowledge-Graph-Builder
streamlit run app.py --server.headless true
```

（若本机无 Neo4j/LLM Key，图谱预览与抽取验证按"降级路径"检查——重点验证 UI 不报错、错误提示友好。）

- [ ] **Step 2: 欢迎页检查**

打开 http://localhost:8501 ，确认：
- 页面正常渲染，无 CSS 丢失
- 快速连接区、API Key 检测、帮助折叠正常
- 「开始构建知识图谱」按钮可进入下一步

- [ ] **Step 3: 文件导入确认态检查**

进入步骤 2（文件），导入一个测试 txt 后：
- 点「清空全部」→ 按钮变为「确认清空所有文件？」（primary 红色系提示态）
- 3 秒后不操作，按钮复位为「清空全部」
- 再点两次（间隔<3 秒）→ 文件被清空并出现 toast「已清空所有文件」

- [ ] **Step 4: 审核面板筛选检查**

需要抽取数据。若有 LLM Key + Neo4j：走完整抽取（人工审核模式）。若无：用临时脚本注入审核状态后渲染检查（见 Step 6 降级方案）。检查项：
- 状态筛选 pills 五个选项各自过滤正确
- 搜索框输入实体名/关系类型，结果实时过滤
- 筛选无结果时显示「没有符合筛选条件的三元组」+「重置筛选」按钮，点击后恢复
- 单条确认/删除出现 toast，筛选条件与页码保持
- 「全部确认」第一次点击进入确认态（显示数量文案），第二次点击才批量确认，toast 显示数量
- 分页文案显示「共 N 条」

- [ ] **Step 5: 抽取失败汇总检查（条件允许时）**

构造一个会失败的抽取（如错误 API Key）：
- 处理结束后出现「部分分块处理失败」warning + 失败分块明细 dataframe（文件/分块/错误原因）
- 全失败时显示排查建议 info

- [ ] **Step 6: 完成页检查（降级路径）**

无数据库时：
- 完成页显示空结果排查 warning
- 导出区显示「暂无可导出的数据」caption
- 图谱预览区显示「配置 Neo4j 连接后可在此预览图谱」caption
- 不出现未捕获异常，页面其它部分正常

有数据库 + 已入库数据时：
- 导出 CSV：下载后用 Excel 打开验证中文不乱码、表头 7 列、属性列为 JSON 字符串
- 导出 JSON：下载后 `python -m json.tool` 校验
- 图谱预览：力导向图渲染、节点按类型着色、悬停显示名称、可拖拽、重复三元组只显示一条边
- 预览下方 caption 显示节点/边数量

- [ ] **Step 7: 全量回归 + 记录结果**

Run: `pytest tests/ -v`
Expected: 全部 PASS

把每个检查项的结果（通过/失败+截图或错误信息）汇报给用户；失败项修复后重跑对应步骤。

- [ ] **Step 8: 最终 Commit（如有修复）**

```bash
git add -A
git commit -m "fix: 用户流程测试问题修复"
```
