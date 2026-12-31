# 文档体系升级设计 — README 门面化 / docs 深度文档 / 社区文件 / 实景截图

日期：2026-12-30
状态：已批准
方案：A（双语言完整平行 + Playwright 真实截图）

## 背景与目标

对照顶级开源项目（LangChain / Streamlit / LightRAG）README 标准，当前项目文档差距：

**硬伤**：LICENSE 文件缺失（徽章与章节声称 MIT）；无截图演示；README 未覆盖新功能（图谱预览/导出/审核筛选/任务终止/失败汇总）；无 CHANGELOG。
**结构缺口**：单文件 README 大而全不深；无 CONTRIBUTING/CODE_OF_CONDUCT/Issue 模板；项目结构图过时（缺 process_runner.py、job_manager.py、graph_preview.py、triple_exporter.py、error_messages.py 等）；.env.example 未逐项说明。

目标：README 门面化 + docs/ 分文件深度文档（中英平行）+ 社区文件三件套 + CHANGELOG + 真实截图。

明确不做（YAGNI）：GitHub Actions CI、CODE_OF_CONDUCT.md（单人项目暂缓）、Wiki、版本发布流程自动化。

## 第 1 节：文档体系结构

```
README.md (英)              门面：徽章 + 首图 + 特性 + 快速开始 + 文档链接表 + FAQ
README.zh-CN.md (中)        同结构中文版，语义严格一致
docs/
├── en/
│   ├── user-guide.md       用户手册：7步完整 walkthrough（含截图）、新功能操作说明
│   ├── configuration.md    配置指南：.env 逐项、6家LLM对比、Neo4j三种部署配置、参数调优
│   ├── schema-guide.md     Schema 教程：YAML 语法、3个完整示例、常见错误、质量调优
│   └── development.md      开发者指南：架构图、模块职责表、测试、代码规范、Docker 构建
├── zh/                     四份中文对应
└── images/                 Playwright 截图（welcome/schema/import/config/extraction/review/complete/graph-preview.png）
CONTRIBUTING.md             中英双语：环境搭建、分支规范、commit 规范、PR 清单
CHANGELOG.md                Keep a Changelog 格式
.github/ISSUE_TEMPLATE/     bug_report.md + feature_request.md（英文，GitHub 惯例）
.github/PULL_REQUEST_TEMPLATE.md
LICENSE                     MIT, Copyright (c) 2025-2026 happy-momo
```

README 删除的深度内容迁移：架构图与项目结构 → development.md；使用指南全文 → user-guide.md；配置指南全文 → configuration.md。

## 第 2 节：README 门面结构（两语言同构）

1. 标题 + 一句话简介 + 徽章行（License 徽章指向真实 LICENSE 文件）
2. 首屏截图（完成页图谱预览，最具冲击力）
3. Features：更新为 14 项（新增：图谱可视化预览 / CSV·JSON 导出 / 任务终止与断点续传）
4. Quick Start：Docker 与本地开发两条路径，各 10 行内
5. Documentation：四份深度文档的中英链接表
6. FAQ：保留 6 条常见 + 新增 2 条（导出乱码？图谱预览空白？）
7. Contributing：精简，链接 CONTRIBUTING.md
8. License + Acknowledgements

## 第 3 节：截图生产流程

1. 后台启动 `streamlit run app.py --server.port 8501`
2. Playwright（chromium，1440×900 视口）依次导航截图：
   - welcome.png（欢迎页全貌）
   - schema.png（Schema 配置页 + 结构图标签）
   - import.png（文件导入页，含已导入文件列表）
   - config.png（配置连接页）
   - extraction.png（抽取进度页，若有运行中任务；无则截开始按钮态）
   - review.png（审核面板，含筛选 pills 与三元组卡片——用注入数据）
   - complete.png（完成页统计+导出区）
   - graph-preview.png（图谱预览特写，Neo4j 真实数据 1594 节点）
3. PNG 存 docs/images/，README 用相对路径引用
4. 截图过程发现的 UI 缺陷记录到任务清单（不阻塞文档任务）

## 第 4 节：CHANGELOG 内容（按 git 历史归纳）

- **[Unreleased]**
  - Added: 完成页 pyvis 图谱可视化预览；CSV/JSON 三元组导出；审核面板状态筛选与搜索；抽取失败分块汇总表；任务终止机制（job_manager）；错误文案公共模块
  - Fixed: 审核面板重置筛选控件状态；进度断点防止重复录入
  - Changed: progress_tracker 完成后重置 IDLE
- **[0.2.0]** Docker Compose 一键部署（含 Neo4j）；中英双语 README；配置缓存；进度条点击跳转
- **[0.1.0]** 初始版本：7 步向导、Schema 模板/YAML/手动三模式、LLM 双路由抽取、Neo4j 入库、断点续传、审核双模式

## 测试计划

- 文档正确性：所有 README/docs 内部链接与跨文件相对路径逐一验证（本地文件存在性检查脚本）
- 徽章链接有效性：LICENSE 徽章指向 LICENSE 文件
- 截图验证：所有引用图片文件存在且非空
- 内容一致性：中英 README 章节结构对照

## 涉及文件清单

| 文件 | 变更 |
|------|------|
| `LICENSE` | 新增 MIT |
| `README.md` / `README.zh-CN.md` | 重写为门面版 |
| `docs/en/{user-guide,configuration,schema-guide,development}.md` | 新增 |
| `docs/zh/{user-guide,configuration,schema-guide,development}.md` | 新增 |
| `docs/images/*.png` | 新增 8 张截图 |
| `CONTRIBUTING.md` | 新增中英双语 |
| `CHANGELOG.md` | 新增 |
| `.github/ISSUE_TEMPLATE/{bug_report,feature_request}.md` | 新增 |
| `.github/PULL_REQUEST_TEMPLATE.md` | 新增 |
| `scripts/verify_docs.py` | 新增：链接/图片存在性校验脚本 |
