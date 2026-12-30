# KG AI Builder 🧠 → 🕸️

<p align="center">
  <strong>从文本到知识图谱的智能转换 — AI 驱动的知识图谱构建工具</strong>
</p>

<p align="center">
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/stargazers">
    <img src="https://img.shields.io/github/stars/happy-momo/EASY-Knowledge-Graph-Builder?style=flat-square&logo=github" alt="GitHub stars">
  </a>
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/network">
    <img src="https://img.shields.io/github/forks/happy-momo/EASY-Knowledge-Graph-Builder?style=flat-square&logo=github" alt="GitHub forks">
  </a>
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/issues">
    <img src="https://img.shields.io/github/issues/happy-momo/EASY-Knowledge-Graph-Builder?style=flat-square&logo=github" alt="GitHub issues">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square" alt="License">
  </a>
  <a href="README.md">
    <img src="https://img.shields.io/badge/Language-English-blue?style=flat-square" alt="English">
  </a>
</p>

<p align="center">
  <img src="docs/images/graph-preview.png" alt="KG AI Builder — 交互式知识图谱预览" width="800">
</p>

---

## ✨ 功能特点

| 功能 | 说明 |
|------|------|
| 🎯 **多模型支持** | 智谱AI GLM、OpenAI GPT、Anthropic Claude、Google Gemini、阿里云通义千问、DeepSeek、Moonshot 及自定义 OpenAI 兼容端点 |
| 🚀 **一键部署** | 内置 Docker Compose，一条命令启动完整服务（应用 + Neo4j） |
| 📊 **向导式界面** | 直观的 7 步流程，步骤条可点击回跳 |
| 📚 **多格式文档** | PDF、DOCX、XLSX、TXT — 单文件或文件夹批量导入 |
| 🔗 **智能抽取** | LLM 驱动的实体/关系/属性抽取，Schema 约束输出 |
| 📝 **灵活 Schema** | 预设模板、YAML 上传、手动输入三种方式，支持结构图预览 |
| 🖼️ **图谱预览** | 完成页内嵌交互式力导向知识图谱 |
| 📤 **CSV / JSON 导出** | 一键导出三元组（UTF-8 BOM，Excel 直接打开不乱码） |
| 🔍 **审核工作流** | 人工审核支持筛选、搜索、批量操作与逐条编辑 |
| ⏹️ **安全终止与续传** | 随时终止抽取；恢复处理不重复录入 |
| ⚡ **实时进度** | 实时进度、分块失败明细、剩余时间预估 |
| 🗄️ **Neo4j 集成** | 安全 Cypher 生成；Neo4j Browser 浏览结果 |
| 🐳 **跨平台** | Docker / Windows / macOS / Linux |

---

## 🚀 快速开始

### 方式一：Docker Compose（推荐）

```bash
git clone https://github.com/happy-momo/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

cp .env.example .env        # 编辑 .env — 填入至少一个 LLM API Key
docker compose up -d        # 首次启动需下载镜像（约 2-5 分钟）
```

访问：

- **KG Builder**: http://localhost:8501
- **Neo4j Browser**: http://localhost:7474（用户 `neo4j`，密码 `password123`）

> 常用命令：`docker compose logs -f` · `docker compose down` · `docker compose up -d --build`（更新）

### 方式二：本地运行

需要 Python 3.10+ 与运行中的 Neo4j 5.0+。

```bash
git clone https://github.com/happy-momo/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env        # 填入 API Key 与 Neo4j 连接信息
streamlit run app.py        # 打开 http://localhost:8501
```

---

## 📖 文档

| 文档 | 中文 | English |
|------|------|---------|
| **用户手册** — 7 步完整操作，覆盖全部功能 | [用户手册](docs/zh/user-guide.md) | [User Guide](docs/en/user-guide.md) |
| **配置指南** — 环境变量、LLM 服务商、Neo4j、调优 | [配置指南](docs/zh/configuration.md) | [Configuration](docs/en/configuration.md) |
| **Schema 教程** — YAML 语法、示例、质量调优 | [Schema 教程](docs/zh/schema-guide.md) | [Schema Guide](docs/en/schema-guide.md) |
| **开发者指南** — 架构、模块、测试 | [开发者指南](docs/zh/development.md) | [Development](docs/en/development.md) |

还有：[更新日志](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md)

---

## 📸 界面截图

| 审核面板 | 完成页与导出 |
|----------|--------------|
| ![审核面板](docs/images/review.png) | ![完成页](docs/images/complete.png) |

---

## ❓ 常见问题

<details>
<summary><b>需要配置多个 API Key 吗？</b></summary>

不需要，一个 LLM 服务商的 Key 即可。中文文档推荐从智谱AI（`glm-4-flash`）开始，成本低。
</details>

<details>
<summary><b>端口被占用？</b></summary>

修改 `docker-compose.yml` 中的端口映射，如 `"8502:8501"`。
</details>

<details>
<summary><b>抽取结果不准确？</b></summary>

换更强的模型（如 `gpt-4o` 替代 `gpt-4o-mini`）、降低 `LLM_TEMPERATURE`、收紧 Schema。完整排查清单见[调优建议](docs/zh/configuration.md#调优建议)。
</details>

<details>
<summary><b>数据存在哪里？</b></summary>

Neo4j 数据：Docker 卷 `kg-neo4j-data`。应用会话数据：`.data/` 目录（Docker 中为卷 `kg-builder-data`）。
</details>

<details>
<summary><b>导出的 CSV 在 Excel 里乱码？</b></summary>

请使用完成页的「下载 CSV」按钮 —— 自带 UTF-8 BOM，Excel 直接打开中文正常。
</details>

<details>
<summary><b>图谱预览是空的？</b></summary>

预览读取 Neo4j 中的数据 —— 请在配置步骤确认连接信息正确，且已完成至少一次入库。详见[用户手册](docs/zh/user-guide.md#步骤-7完成与导出)。
</details>

<details>
<summary><b>如何安全停止抽取？</b></summary>

抽取过程中点击「⏹ 终止任务」。当前分块处理完后保存进度，之后可恢复继续，不会重复录入。
</details>

<details>
<summary><b>如何修改 Neo4j 密码？</b></summary>

访问 http://localhost:7474 登录，执行 <code>ALTER CURRENT USER SET PASSWORD FROM '旧密码' TO '新密码';</code>，然后同步修改 <code>.env</code> 中的 <code>NEO4J_PASSWORD</code>。
</details>

---

## 🤝 贡献

欢迎贡献！环境搭建、分支/提交规范与 PR 清单见 [CONTRIBUTING.md](CONTRIBUTING.md)。

1. Fork 仓库并从 `dev` 分支切出功能分支
2. 修改代码并附带测试（`pytest tests/ -v` 需全部通过）
3. 向 `dev` 分支发起 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 — 详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- [Streamlit](https://streamlit.io/) — 强大的 Web 应用框架
- [LangChain](https://www.langchain.com/) — LLM 应用框架
- [Neo4j](https://neo4j.com/) — 领先的图数据库
- [pyvis](https://github.com/WestHealth/pyvis) — 页面内图谱可视化
- 所有贡献者和用户的反馈支持

---

<p align="center">
  <strong>如果这个项目对您有帮助，请给它一个 ⭐️！</strong>
</p>

<p align="center">
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder">GitHub Repository</a>
  ·
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/issues">报告问题</a>
  ·
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/issues">功能建议</a>
</p>
