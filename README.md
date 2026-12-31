# KG AI Builder 🧠 → 🕸️

<p align="center">
  <strong>AI-Powered Knowledge Graph Builder — Transform Text into Structured Knowledge</strong>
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
  <a href="README.zh-CN.md">
    <img src="https://img.shields.io/badge/Language-中文-blue?style=flat-square" alt="Chinese">
  </a>
</p>

<p align="center">
  <img src="docs/images/graph-preview.png" alt="KG AI Builder — interactive knowledge graph preview" width="800">
</p>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎯 **Multi-Model Support** | ZhipuAI GLM, OpenAI GPT, Anthropic Claude, Google Gemini, Alibaba Qwen, DeepSeek, Moonshot & custom OpenAI-compatible endpoints |
| 🚀 **One-Click Deploy** | Docker Compose included — one command starts the full stack (app + Neo4j) |
| 📊 **Guided Web UI** | Intuitive 7-step wizard with clickable step navigation |
| 📚 **Multi-Format Documents** | PDF, DOCX, XLSX, TXT — single file or batch folder import |
| 🔗 **Smart Extraction** | LLM-driven entity/relation/attribute extraction with schema-constrained output |
| 📝 **Flexible Schema** | Preset templates, YAML upload, or manual input — with structure graph preview |
| 🖼️ **Graph Preview** | Interactive force-directed knowledge graph right on the completion page |
| 📤 **CSV / JSON Export** | One-click export of extracted triples (Excel-friendly UTF-8 BOM) |
| 🔍 **Review Workflow** | Filter, search, bulk actions and per-triple editing in manual review mode |
| ⏹️ **Safe Abort & Resume** | Stop extraction anytime; resume later without duplicate imports |
| ⚡ **Real-Time Progress** | Live progress, per-chunk failure summary, and ETA |
| 🗄️ **Neo4j Integration** | Safe Cypher generation; browse results in Neo4j Browser |
| 🐳 **Cross-Platform** | Docker / Windows / macOS / Linux |

---

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
git clone https://github.com/happy-momo/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

cp .env.example .env        # edit .env — fill in at least one LLM API Key
docker compose up -d        # first run downloads images (~2-5 min)
```

Open:

- **KG Builder**: http://localhost:8501
- **Neo4j Browser**: http://localhost:7474 (user `neo4j`, password `password123`)

> Common commands: `docker compose logs -f` · `docker compose down` · `docker compose up -d --build` (update)

### Option 2: Local Development

Requires Python 3.10+ and a running Neo4j 5.0+.

```bash
git clone https://github.com/happy-momo/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env        # fill in API Key and Neo4j connection
streamlit run app.py        # open http://localhost:8501
```

---

## 📖 Documentation

| Document | 中文 | English |
|----------|------|---------|
| **User Guide** — 7-step walkthrough, all features | [用户手册](docs/zh/user-guide.md) | [User Guide](docs/en/user-guide.md) |
| **Configuration** — env vars, LLM providers, Neo4j, tuning | [配置指南](docs/zh/configuration.md) | [Configuration](docs/en/configuration.md) |
| **Schema Guide** — YAML syntax, examples, quality tuning | [Schema 教程](docs/zh/schema-guide.md) | [Schema Guide](docs/en/schema-guide.md) |
| **Development** — architecture, modules, testing | [开发者指南](docs/zh/development.md) | [Development](docs/en/development.md) |

Also: [CHANGELOG](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

---

## 📸 Screenshots

| Review panel | Completion & export |
|--------------|---------------------|
| ![Review panel](docs/images/review.png) | ![Completion page](docs/images/complete.png) |

---

## ❓ FAQ

<details>
<summary><b>Do I need multiple API Keys?</b></summary>

No — one LLM provider key is enough. ZhipuAI (`glm-4-flash`) is a good low-cost starting point for Chinese documents.
</details>

<details>
<summary><b>Port already in use?</b></summary>

Change the port mapping in `docker-compose.yml`, e.g. `"8502:8501"`.
</details>

<details>
<summary><b>Extraction results are inaccurate?</b></summary>

Use a stronger model (e.g. `gpt-4o` instead of `gpt-4o-mini`), lower `LLM_TEMPERATURE`, and tighten your schema. Full checklist: [tuning tips](docs/en/configuration.md#tuning-tips).
</details>

<details>
<summary><b>Where is my data stored?</b></summary>

Neo4j data: Docker volume `kg-neo4j-data`. App session data: `.data/` directory (volume `kg-builder-data` in Docker).
</details>

<details>
<summary><b>The exported CSV shows garbled text in Excel?</b></summary>

Use the "Download CSV" button on the completion page — it includes a UTF-8 BOM for Excel compatibility.
</details>

<details>
<summary><b>The graph preview is empty?</b></summary>

The preview reads from Neo4j — verify the connection in the Config step and make sure at least one save completed. Details: [user guide](docs/en/user-guide.md#step-7-complete--export).
</details>

<details>
<summary><b>How do I stop an extraction safely?</b></summary>

Click "⏹ Stop Job" during extraction. The current chunk finishes, progress is saved, and you can resume later — no duplicate imports.
</details>

<details>
<summary><b>How do I change the Neo4j password?</b></summary>

Log in at http://localhost:7474, run <code>ALTER CURRENT USER SET PASSWORD FROM 'old' TO 'new';</code>, then update <code>NEO4J_PASSWORD</code> in <code>.env</code>.
</details>

---

## 🤝 Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, branch/commit conventions, and the PR checklist.

1. Fork the repository and branch off `dev`
2. Make your changes with tests (`pytest tests/ -v` must pass)
3. Open a Pull Request targeting `dev`

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [Streamlit](https://streamlit.io/) — The web app framework
- [LangChain](https://www.langchain.com/) — LLM application framework
- [Neo4j](https://neo4j.com/) — The leading graph database
- [pyvis](https://github.com/WestHealth/pyvis) — In-page graph visualization
- All contributors and users for their feedback and support

---

<p align="center">
  <strong>If you find this project helpful, please give it a ⭐️!</strong>
</p>

<p align="center">
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder">GitHub Repository</a>
  ·
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/issues">Report Bug</a>
  ·
  <a href="https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/issues">Request Feature</a>
</p>
