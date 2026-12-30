# 文档体系升级 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 按规格完成 README 门面化 + docs/ 中英深度文档 + 社区文件 + Playwright 实景截图。

**Architecture:** 截图先行（产出被所有文档引用的资产）→ LICENSE/社区文件 → CHANGELOG → 四份中文深度文档 → 四份英文深度文档 → 双语 README 重写 → 校验脚本跑通。

**Tech Stack:** Markdown, Playwright (chromium), Streamlit (running app)

**Spec:** `docs/superpowers/specs/2026-12-30-docs-upgrade-design.md`

## Global Constraints

- 中英文档语义严格一致（非逐句直译）
- 所有截图 1440×900 PNG，存 docs/images/，相对路径引用
- 文档内链接全部用相对路径（GitHub 渲染 + 本地可读）
- 文案与代码实际行为一致：步骤名用 STEPS 定义（欢迎/Schema/文件/配置/抽取/审核/完成，7 步）
- FAQ/配置说明必须与 .env.example、docker-compose.yml 实际键名一致
- CHANGELOG 格式遵循 Keep a Changelog 1.1.0

---

### Task 1: LICENSE + 社区文件

**Files:** Create `LICENSE`, `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/feature_request.md`, `.github/PULL_REQUEST_TEMPLATE.md`

- [ ] **Step 1:** 写 MIT LICENSE（Copyright (c) 2025-2026 happy-momo）
- [ ] **Step 2:** 写 CONTRIBUTING.md（中英双节：环境搭建/分支规范 feat|fix|docs 前缀/commit 格式/PR 清单/测试要求）
- [ ] **Step 3:** 写 Issue 模板（bug: 环境/复现步骤/期望/实际/日志；feature: 问题场景/期望方案/备选）与 PR 模板（变更说明/测试情况/自检清单）
- [ ] **Step 4:** Commit `docs: add LICENSE, CONTRIBUTING and GitHub templates`

### Task 2: Playwright 实景截图（8 张）

**Files:** Create `docs/images/{welcome,schema,import,config,extraction,review,complete,graph-preview}.png`, `scripts/capture_screens.py`

**Interfaces:** Produces: 8 张 PNG（后续所有文档引用）；UI 缺陷记录（若有）

- [ ] **Step 1:** 启动 streamlit（后台，8501 端口；若已运行则复用）
- [ ] **Step 2:** 写 `scripts/capture_screens.py`：Playwright chromium，视口 1440×900，按步骤导航（URL query `?nav_step=N` 可直接跳步），注入审核演示数据（直接操作 progress_tracker 不可行——改用 UI 操作或接受审核页空态；实际以可跳转页面截图为准），等待 Streamlit 渲染完成（等待 `stApp` + 延时）后截图
- [ ] **Step 3:** 运行脚本，验证 8 张 PNG 均生成且 >10KB（防空白截图）
- [ ] **Step 4:** 人工目检（Read 工具看图），关键页重截直至清晰
- [ ] **Step 5:** Commit `docs: add real UI screenshots via Playwright`

### Task 3: CHANGELOG.md

- [ ] **Step 1:** 按规格第 4 节写 Keep a Changelog 格式（Unreleased/0.2.0/0.1.0）
- [ ] **Step 2:** Commit `docs: add CHANGELOG`

### Task 4: 中文深度文档 4 份

**Files:** Create `docs/zh/{user-guide,configuration,schema-guide,development}.md`

- [ ] **Step 1:** user-guide.md：7 步完整 walkthrough（每步嵌截图）+ 新功能操作（筛选/搜索/二次确认/toast/图谱预览/导出/任务终止/失败明细表）+ 常见操作问题
- [ ] **Step 2:** configuration.md：.env 逐项表（对照 .env.example 实际键）、6 家 LLM 对比表（对照 utils/llm_config.py 实际 preset）、Neo4j 三种部署（Docker/本地/远程）、应用参数（CHUNK_SIZE/CHUNK_MIN_SIZE/LLM_TEMPERATURE）与调优建议
- [ ] **Step 3:** schema-guide.md：YAML 语法逐字段说明、3 个完整示例（人物组织/概念关系/领域定制）、validate_schema 规则、常见错误（类型不匹配/属性缺失/YAML 缩进）、抽取质量调优
- [ ] **Step 4:** development.md：架构图（更新版含 job_manager/process_runner/graph_preview）、模块职责表、测试运行、代码规范（PEP8/类型注解/Google docstring）、Docker 构建、调试技巧
- [ ] **Step 5:** Commit `docs: add Chinese deep-dive documentation (4 guides)`

### Task 5: 英文深度文档 4 份

**Files:** Create `docs/en/{user-guide,configuration,schema-guide,development}.md`

- [ ] **Step 1-5:** 与 Task 4 语义一致的英文版，镜像截图引用；Commit `docs: add English deep-dive documentation (4 guides)`

### Task 6: 双语 README 重写（门面版）

**Files:** Modify `README.md`, `README.zh-CN.md`

- [ ] **Step 1:** 重写 README.md：徽章行（License 指向 LICENSE）→ 首图 graph-preview.png → Features 14 项 → Quick Start（Docker/本地两条路径精简版）→ Documentation 链接表（4 深度文档 ×2 语言 + CHANGELOG/CONTRIBUTING）→ FAQ 8 条 → Contributing 精简 → License/Acknowledgements
- [ ] **Step 2:** 重写 README.zh-CN.md 同构中文版
- [ ] **Step 3:** Commit `docs: rewrite READMEs as landing pages linking deep docs`

### Task 7: 校验脚本 + 终验

**Files:** Create `scripts/verify_docs.py`

- [ ] **Step 1:** 写校验脚本：扫描 README*.md 与 docs/**/*.md 中的相对链接与图片引用，验证目标文件存在；验证 docs/images/ 内被引用图片非空；输出缺失清单，exit 1 on failure
- [ ] **Step 2:** 运行至全绿；修复所有断链
- [ ] **Step 3:** 停止 streamlit 后台进程（若由本任务启动）
- [ ] **Step 4:** Commit `docs: add docs link verifier and fix all links`
