# 前端 UX 增强设计 — 交互反馈 / 审核筛选 / 图谱预览与导出

日期：2026-12-30
状态：已批准
方案：A（逐页增强，在现有 7 步 Streamlit 架构内改进，不推翻现有视觉系统）

## 背景与目标

KG AI Builder 是 Streamlit 构建的 7 步向导（欢迎 → Schema → 导入 → 配置 → 抽取 → 审核 → 完成），已有完整设计系统（`styles/main.css` 设计令牌 + SVG 图标库）。

本次优化目标（依据 `ui-ux-pro-max` skill 的 UX 准则排查）：

1. **交互体验与反馈**：危险操作二次确认、空状态引导、操作 toast 反馈
2. **审核面板**：状态筛选 + 关键词搜索，提升大量三元组审核效率
3. **功能增强**：完成页内嵌图谱可视化预览、三元组 CSV/JSON 导出
4. **抽取反馈**：失败分块汇总表格

明确不做（YAGNI）：暗色模式、移动端适配专项、视觉风格变更、审核面板改 data_editor。

## 第 1 节：交互反馈与安全确认

### 危险操作二次确认（UX: confirmation-dialogs）

用「确认态按钮」模式实现：点击危险按钮 → 变为红色确认文案按钮（如"确认清空？"）→ 再点才执行；3 秒无操作自动复位。用 `session_state` 存时间戳（`time.time()`），渲染时超过 3 秒即视为未进入确认态。不引入新组件。

覆盖的操作：

| 位置 | 按钮 | 确认文案 |
|------|------|---------|
| 文件导入页 `render_file_list` | 清空全部 | 确认清空所有文件？ |
| 审核面板 `render_quick_actions` | 全部确认 | 确认全部 N 条待审核？ |
| 审核面板 `render_quick_actions` | 跳过审核 | 跳过审核并采用全部原始结果？ |

「移除单个文件」保持直接执行（低风险，可重新导入）。

### 空状态引导（UX: empty-states）

- 审核面板筛选后无结果：显示"没有符合筛选条件的三元组"+ 重置筛选按钮
- 完成页统计为 0（无三元组）：给出排查建议（Schema 过严 / 文档语言与 Schema 不匹配 / 模型能力不足）

### 操作 toast 反馈（UX: success-feedback）

- 单条确认/删除/编辑保存后 `st.toast` 轻提示（如"已确认 #12"），不打断审核节奏
- 批量确认完成后 toast 显示数量（"已确认 23 条"）

## 第 2 节：审核面板筛选与搜索

### 新增控件（统计指标下方、分页上方）

- **状态筛选**：`st.pills`（全部 / 待审核 / 已确认 / 已编辑 / 已删除），默认「全部」，存 `session_state['review_status_filter']`
- **搜索框**：文本输入，过滤头实体名、尾实体名、关系类型的子串匹配（不区分大小写），存 `session_state['review_search']`
- 组合过滤：先按状态、再按关键词

### 实现要点

- `TripleReviewState` 新增方法 `get_filtered_indices(status_filter, keyword) -> List[int]`，返回筛选后原始索引列表
- 分页与卡片渲染基于筛选后索引；卡片显示的「三元组 #N」用原始索引，保证编辑/删除定位正确
- 批量操作（全部确认）作用于全部 pending，不受筛选影响；「完成审核」禁用条件不变（`total_to_save == 0`）
- 筛选变化时重置页码到第 1 页；筛选条件与页码持久在 `session_state`，单条操作 rerun 后保留

## 第 3 节：完成页图谱预览 + 结果导出

### 图谱预览（新组件 `components/graph_preview.py`）

- 依赖：`pyvis`（新增到 `requirements.txt`，本地渲染无外部请求）
- 数据：`Neo4jManager.fetch_graph(limit=200)` 新方法，执行 `MATCH (n)-[r]->(m) RETURN n, r, m LIMIT $limit`，返回节点/边列表（含标签与属性）
- 渲染：pyvis 力导向图；节点按实体类型着色（固定色板循环取色）；悬停显示属性；生成 HTML 用 `streamlit.components.html()` 内嵌，高度约 500px
- 错误处理：连接失败显示友好错误 + 重试按钮；空图谱显示引导文案
- 错误文案：将 `app.py` 的 `_ERROR_MAP` / `_friendly_error` / `_show_error` 提取到新模块 `utils/error_messages.py`，app.py 与新组件共用

### 结果导出（完成页）

- **CSV**：列 `head, head_type, head_properties, relation, tail, tail_type, tail_properties`；属性列序列化为 JSON 字符串；UTF-8 BOM（Excel 中文兼容）
- **JSON**：完整三元组结构
- 数据源：优先 `progress_tracker.get_all_triples()`（与入库数据一致）；为空时回退从 Neo4j 读回
- 文件名带时间戳：`kg_triples_YYYYMMDD_HHMM.csv` / `.json`

### 完成页布局

```
[统计指标区（现有）]
[导出下载：CSV / JSON 并排按钮]
[图谱预览 expander（默认展开，内嵌 pyvis）]
[重新开始按钮（现有）]
```

## 第 4 节：抽取失败汇总 + 全局收尾

### 失败分块汇总表

- `progress_tracker` 新增 `get_failed_chunks()`，返回 `[{'file_name', 'chunk_index', 'error'}]`（来自已记录的 `update_chunk_error`）
- 抽取结束后：部分失败时，warning 文案下方用 `st.dataframe` 展示明细（文件名、分块序号、错误原因截断 100 字符）；全部失败时额外给排查建议（API Key / 模型可用性）

### 测试计划

- 审核筛选：`get_filtered_indices` 单元测试（状态+关键词组合、空结果、原始索引映射）
- 导出：CSV/JSON 生成单元测试（BOM 头、属性 JSON 序列化、空数据）
- `Neo4jManager.fetch_graph` / `progress_tracker.get_failed_chunks`：mock 驱动的单元测试
- 现有 `pytest tests/` 全量回归

### 依赖变更

仅新增 `pyvis`。

## 涉及文件清单

| 文件 | 变更 |
|------|------|
| `utils/error_messages.py` | 新增：错误文案映射公共模块 |
| `utils/progress_tracker.py` | 新增 `get_failed_chunks()` |
| `utils/neo4j_manager.py` | 新增 `fetch_graph(limit)` |
| `components/review_panel.py` | 筛选/搜索/确认态按钮/toast/空状态 |
| `components/graph_preview.py` | 新增：pyvis 图谱预览 |
| `components/file_import.py` | 清空全部二次确认 |
| `components/step_navigation.py` | 无（导航已有 tooltip） |
| `components/process_display.py` | `render_completion_page`：导出按钮 + 图谱预览 + 空统计引导 |
| `app.py` | 抽取失败汇总表、错误文案模块迁移、toast 调用 |
| `requirements.txt` | + pyvis |
| `tests/test_new_features.py` | 新增单元测试 |
