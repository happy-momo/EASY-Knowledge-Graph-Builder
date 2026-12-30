# Development Guide

> KG AI Builder developer guide — architecture, modules, testing, and workflow

[Back to README](../../README.md) | [User Guide](user-guide.md) | [Configuration](configuration.md) | [Schema Guide](schema-guide.md)

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Module Responsibilities](#module-responsibilities)
- [Setup](#setup)
- [Running Tests](#running-tests)
- [Code Style](#code-style)
- [Docker Build](#docker-build)
- [Debugging Tips](#debugging-tips)

---

## Architecture Overview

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
│  │  │ (fragment poll)  │ │ (completion preview+export) │  ││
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
│ dual-route:  │                     │  Port 7474/7687  │
│ OpenAI-comp. │                     └──────────────────┘
│ / native LC  │
└──────────────┘
```

**Key design points:**

- **7-step wizard**: `app.py` dispatches to step renderers by `current_step`; data flows between steps via `session_state`
- **Step navigation**: clicking a step writes `?nav_step=N` to the URL via JS; `handle_step_navigation()` reads it and reruns
- **Non-blocking extraction**: the extraction loop runs in a background thread (managed by `job_manager`); the UI polls progress every second via `st.fragment(run_every=1.0)`; "Stop Job" signals the worker through a `threading.Event`
- **Resume support**: per-chunk state (including triples) persists to `.data/session/progress.json`; on resume, chunks are deduplicated by index

## Module Responsibilities

| Module | Responsibility |
|--------|----------------|
| `app.py` | Entry point: state init, step dispatch, extraction orchestration, review actions |
| `components/step_navigation.py` | Step bar rendering (HTML+JS) and URL deep-link parsing |
| `components/welcome_page.py` | Welcome page: environment detection, quick connect |
| `components/schema_templates.py` | Three schema input modes, validation (`validate_schema`), structure graph preview |
| `components/file_import.py` | Upload/folder import, file list (search/pagination/chunk preview) |
| `components/config_page.py` | LLM & Neo4j configuration, connection tests, caching |
| `components/review_panel.py` | Review panel: filtering (`get_filtered_indices`), confirm-state button (`render_confirm_button`), edit form, bulk actions |
| `components/process_display.py` | Progress display, completion page (stats/export/graph entry) |
| `components/process_runner.py` | Extraction fragment: live progress + stop button |
| `components/graph_preview.py` | pyvis force-directed graph builder (`build_pyvis_html`) and renderer |
| `components/icons.py` | Unified SVG icon library (cross-platform consistent; emoji icons forbidden) |
| `utils/llm_config.py` | LLM dual-route config (OpenAI-compatible registry + native LangChain) |
| `utils/extractor.py` | Triple extraction engine: prompt building, response parsing, filtering |
| `utils/cypher_generator.py` | Triples → safe Cypher (parameterized, escaped) |
| `utils/neo4j_manager.py` | Neo4j operations: connect, execute, statistics, `fetch_graph` |
| `utils/job_manager.py` | Extraction job lifecycle (thread management, abort event, result recording) |
| `utils/progress_tracker.py` | Chunk-level progress persistence, resume, `get_failed_chunks` |
| `utils/state_manager.py` | Generic JSON persistence (atomic writes) |
| `utils/file_manager.py` | Uploaded file management, chunk cache |
| `utils/triple_exporter.py` | CSV (UTF-8 BOM) / JSON export |
| `utils/error_messages.py` | Friendly error message mapping (`friendly_error` / `show_error`) |
| `utils/schema_visualizer.py` | Schema structure graph rendering |
| `utils/doc_loader.py` | PDF/DOCX/XLSX/TXT parsing and chunking |
| `utils/folder_loader.py` | Folder scanning and batch loading |
| `utils/env_checker.py` | Environment variable detection |

## Setup

```bash
git clone https://github.com/happy-momo/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
pip install pytest pytest-cov  # test dependencies

cp .env.example .env  # fill in API key and Neo4j info
streamlit run app.py
```

## Running Tests

```bash
# Full suite (isolated storage; never touches the real .data/)
pytest tests/ -v

# Coverage
pytest tests/ --cov=utils --cov=components --cov-report=term-missing -v

# Single case
pytest tests/test_new_features.py::TestReviewFilter -v
```

**Testing notes:**

- The autouse fixture in `tests/conftest.py` redirects StateManager/FileManager/ProgressTracker to `tmp_path`, so tests are isolated by construction
- UI logic testing is layered: pure logic (e.g. filter functions) gets unit tests; page behavior can be driven with `streamlit.testing.v1.AppTest`
- Neo4j tests use a fake driver (see `TestFetchGraph`) — no real database required

## Code Style

- Python PEP 8; import order: stdlib → third-party → local
- Public functions: type hints + Google-style docstrings
- **All user-facing copy in Simplified Chinese**
- Escape all dynamic HTML content with `html.escape` (injection safety)
- Icons: use `components/icons.py` SVGs, never emoji
- Colors/spacing: use CSS variables from `styles/main.css` (`var(--text-primary)` etc.), no hardcoded values
- Streamlit singletons (progress_tracker etc.): mind test isolation and thread safety

## Docker Build

```bash
# Build image
docker build -t kg-builder .

# Build and start with compose
docker compose up -d --build

# Logs
docker compose logs -f kg-builder
```

The Dockerfile is based on python:3.10-slim, installs requirements, and starts with `streamlit run app.py --server.port 8501`; `/app/.data` is the persistence volume mount point.

## Debugging Tips

**UI debugging**: `streamlit run app.py` hot-reloads; in DevTools, Streamlit elements carry `data-testid` attributes (e.g. `stMain`) — use these for custom CSS selectors.

**Deep-link to a step**: `http://localhost:8501/?nav_step=4` (prerequisite data must exist, otherwise the page may show its empty/guide state).

**Stuck extraction**:
1. Check `docker compose logs -f` or console output (logging is configured at INFO)
2. The failed-chunk summary table (shown after extraction) lists each chunk's error
3. `.data/session/progress.json` records per-chunk status/error_message for direct inspection

**Inspecting Neo4j data**:

```cypher
// Label distribution
MATCH (n) RETURN labels(n)[0] AS label, count(*) ORDER BY count DESC;
// Sample
MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 50;
```

**Pre-submit checklist** (see [CONTRIBUTING](../../CONTRIBUTING.md)):

```bash
pytest tests/ -v        # all tests pass
# add your change to the Unreleased section of CHANGELOG.md
```
