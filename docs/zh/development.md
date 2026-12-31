# 开发者指南

> KG AI Builder 开发者指南 — 架构、模块、测试与贡献流程

[返回 README](../../README.zh-CN.md) | [用户手册](user-guide.md) | [配置指南](configuration.md) | [Schema 教程](schema-guide.md)

---

## 目录

- [架构概览](#架构概览)
- [模块职责](#模块职责)
- [环境搭建](#环境搭建)
- [运行测试](#运行测试)
- [代码规范](#代码规范)
- [Docker 构建](#docker-构建)
- [调试技巧](#调试技巧)

---

## 架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                    KG AI Builder                            │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  Streamlit Web UI                                       ││
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  ││
│  │  │ Schema   │ │  File    │ │  Config  │ │  Review  │  ││
│  │  │  Config  │ │  Import  │ │  LLM+DB  │ │  Panel   │  ││
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘  ││
│  │  ┌──────────────────┐ ┌─────────────────────────────┐  ││
│  │  │ process_runner   │ │ graph_preview / exporter    │  ││
│  │  │ (fragment 轮询)  │ │ (完成页预览与导出)           │  ││
│  │  └──────────────────┘ └─────────────────────────────┘  ││
│  └─────────────────────────────────────────────────────────┘│
│                           │                                  │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  Core Engine (utils/)                                   ││
│  │  ┌────────────┐ ┌────────────┐ ┌──────────────────┐    ││
│  │  │  Extractor │ │  Cypher    │ │  Neo4j Manager   │    ││
│  │  │  (LLM)     │ │  Generator │ │  (DB + fetch_graph)│   ││
│  │  └────────────┘ └────────────┘ └──────────────────┘    ││
│  │  ┌────────────┐ ┌────────────┐ ┌──────────────────┐    ││
│  │  │  Job       │ │  Progress  │ │  State / File    │    ││
│  │  │  Manager   │ │  Tracker   │ │  Manager         │    ││
│  │  └────────────┘ └────────────┘ └──────────────────┘    ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
         │                                        │
         ▼                                        ▼
┌──────────────┐                     ┌──────────────────┐
│   LLM API    │                     │  Neo4j Database  │
│ 双路由:       │                     │  Port 7474/7687  │
│ OpenAI 兼容 / │                     └──────────────────┘
│ LangChain 原生│
└──────────────┘
```

**关键设计：**

- **7 步向导**：`app.py` 按 `current_step` 分发到各步骤渲染函数；步骤间通过 `session_state` 传递数据
- **步骤导航跳转**：步骤条点击 → JS 写 URL query `?nav_step=N` → `handle_step_navigation()` 读取并 rerun
- **抽取不阻塞 UI**：抽取循环在后台线程运行（`job_manager` 管理），UI 用 `st.fragment(run_every=1.0)` 每秒轮询进度；「终止任务」通过 `threading.Event` 通知工作线程安全退出
- **断点续传**：每个分块的状态（含三元组）持久化到 `.data/session/progress.json`，恢复时按分块索引去重

## 模块职责

| 模块 | 职责 |
|------|------|
| `app.py` | 主入口：状态初始化、步骤分发、抽取流程编排、审核动作处理 |
| `components/step_navigation.py` | 步骤条渲染（HTML+JS）与 URL 深链解析 |
| `components/welcome_page.py` | 欢迎页：环境检测、快速连接 |
| `components/schema_templates.py` | Schema 三种输入方式、校验（`validate_schema`）、结构图预览 |
| `components/file_import.py` | 文件上传/文件夹导入、文件列表（搜索/翻页/分块预览） |
| `components/config_page.py` | LLM 与 Neo4j 连接配置、测试、缓存 |
| `components/review_panel.py` | 审核面板：筛选（`get_filtered_indices`）、确认态按钮（`render_confirm_button`）、编辑表单、批量操作 |
| `components/process_display.py` | 进度显示、完成页（统计/导出/图谱预览入口） |
| `components/process_runner.py` | 抽取进行中的 fragment：实时进度 + 终止按钮 |
| `components/graph_preview.py` | pyvis 力导向图构建（`build_pyvis_html`）与渲染 |
| `components/icons.py` | 统一 SVG 图标库（跨平台一致，禁用 emoji 图标） |
| `utils/llm_config.py` | LLM 双路由配置（OpenAI 兼容注册表 + LangChain 原生） |
| `utils/extractor.py` | 三元组抽取引擎：Prompt 构建、响应解析、过滤 |
| `utils/cypher_generator.py` | 三元组 → 安全 Cypher（参数化、转义） |
| `utils/neo4j_manager.py` | Neo4j 操作：连接、执行、统计、`fetch_graph` |
| `utils/job_manager.py` | 抽取任务生命周期（线程管理、终止事件、结果记录） |
| `utils/progress_tracker.py` | 分块级进度持久化、断点续传、`get_failed_chunks` |
| `utils/state_manager.py` | 通用 JSON 持久化（原子写） |
| `utils/file_manager.py` | 上传文件管理、分块缓存 |
| `utils/triple_exporter.py` | CSV（UTF-8 BOM）/ JSON 导出 |
| `utils/error_messages.py` | 友好错误文案映射（`friendly_error` / `show_error`） |
| `utils/schema_visualizer.py` | Schema 结构图渲染 |
| `utils/doc_loader.py` | PDF/DOCX/XLSX/TXT 解析与分块 |
| `utils/folder_loader.py` | 文件夹扫描与批量加载 |
| `utils/env_checker.py` | 环境变量检测 |

## 环境搭建

```bash
git clone https://github.com/happy-momo/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
pip install pytest pytest-cov  # 测试依赖

cp .env.example .env  # 填入 API Key 与 Neo4j 信息
streamlit run app.py
```

## 运行测试

```bash
# 全量测试（隔离存储，不污染真实 .data/）
pytest tests/ -v

# 覆盖率
pytest tests/ --cov=utils --cov=components --cov-report=term-missing -v

# 单个用例
pytest tests/test_new_features.py::TestReviewFilter -v
```

**测试要点：**

- `tests/conftest.py` 的 autouse 夹具把 StateManager/FileManager/ProgressTracker 重定向到 `tmp_path`，测试天然隔离
- UI 逻辑测试分离：纯逻辑（如筛选函数）走单元测试；页面行为可用 `streamlit.testing.v1.AppTest` 驱动
- Neo4j 相关测试使用 Fake driver（见 `TestFetchGraph`），不依赖真实数据库

## 代码规范

- Python PEP 8；导入顺序：标准库 → 第三方 → 本地模块
- 公开函数使用类型注解 + Google 风格 docstring
- **用户可见文案一律简体中文**
- 动态 HTML 内容必须 `html.escape` 转义（防注入）
- 图标统一用 `components/icons.py` 的 SVG，不用 emoji
- 颜色/间距使用 `styles/main.css` 的 CSS 变量（`var(--text-primary)` 等），不硬编码
- Streamlit 单例（progress_tracker 等）注意测试隔离与线程安全

## Docker 构建

```bash
# 构建镜像
docker build -t kg-builder .

# Compose 构建并启动
docker compose up -d --build

# 查看日志
docker compose logs -f kg-builder
```

Dockerfile 基于 python:3.10-slim，安装 requirements 后以 `streamlit run app.py --server.port 8501` 启动，`/app/.data` 为持久化卷挂载点。

## 调试技巧

**UI 调试**：`streamlit run app.py` 支持热重载；浏览器 DevTools 中 Streamlit 元素带 `data-testid`（如 `stMain`），自定义 CSS 选择器以此为准。

**深链直达某步骤**：`http://localhost:8501/?nav_step=4`（前提是步骤数据就绪，否则页面可能显示引导态）。

**抽取卡住排查**：
1. 看 `docker compose logs -f` 或控制台输出（logging 已配置 INFO 级）
2. 失败分块明细表（抽取完成后）直接展示每块错误原因
3. `.data/session/progress.json` 记录每个分块的 status/error_message，可直接检查

**Neo4j 数据检查**：

```cypher
// 节点类型分布
MATCH (n) RETURN labels(n)[0] AS label, count(*) ORDER BY count DESC;
// 抽样查看
MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 50;
```

**提交前检查**（详见 [CONTRIBUTING](../../CONTRIBUTING.md)）：

```bash
pytest tests/ -v        # 全量测试通过
# CHANGELOG.md 的 Unreleased 段补充本次变更
```
