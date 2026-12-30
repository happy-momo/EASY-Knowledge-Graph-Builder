# Configuration Guide

> KG AI Builder configuration — environment variables, LLM providers, Neo4j, and tuning

[Back to README](../../README.md) | [User Guide](user-guide.md) | [Schema Guide](schema-guide.md) | [Development](development.md)

---

## Table of Contents

- [Environment Variables](#environment-variables)
- [LLM Provider Configuration](#llm-provider-configuration)
- [Neo4j Database Configuration](#neo4j-database-configuration)
- [Application Parameters](#application-parameters)
- [Tuning Tips](#tuning-tips)

---

## Environment Variables

All keys from `.env.example` (copy to `.env` and edit):

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ZHIPU_API_KEY` | one of * | — | ZhipuAI API Key |
| `OPENAI_API_KEY` | one of * | — | OpenAI API Key |
| `ANTHROPIC_API_KEY` | one of * | — | Anthropic Claude API Key |
| `GOOGLE_API_KEY` | one of * | — | Google Gemini API Key |
| `DASHSCOPE_API_KEY` | one of * | — | Alibaba Qwen (DashScope) API Key |
| `DEEPSEEK_API_KEY` | one of * | — | DeepSeek API Key |
| `NEO4J_AUTH` | Docker | `neo4j/password123` | Neo4j container initial auth (`user/password`) |
| `NEO4J_USER` | No | `neo4j` | Neo4j username used by the app |
| `NEO4J_PASSWORD` | No | `password123` | Neo4j password used by the app |
| `NEO4J_URI` | Local dev | `bolt://neo4j:7687` | Neo4j address (use `bolt://localhost:7687` locally) |
| `CHUNK_SIZE` | No | `2000` | Max characters per text chunk |
| `CHUNK_MIN_SIZE` | No | `500` | Min characters per text chunk |
| `LLM_TEMPERATURE` | No | `0.1` | LLM temperature (0.0–1.0) |

> \* Only one LLM key is required. Alternatively skip env vars and enter the key in the web UI (session-only, not persisted beyond app storage).

## LLM Provider Configuration

KG AI Builder uses a **dual-route architecture** to adapt to different provider API formats:

- **Route A (OpenAI-compatible)**: ZhipuAI, Alibaba, DeepSeek, Moonshot, custom endpoints → `ChatOpenAI + base_url`
- **Route B (native LangChain)**: OpenAI / Anthropic / Google → native clients

### Preset Providers

| Provider | Env Variable | Example Models | Endpoint | Sign-up |
|----------|-------------|----------------|----------|---------|
| ZhipuAI | `ZHIPU_API_KEY` | `glm-4`, `glm-4-flash` | open.bigmodel.cn | [open.bigmodel.cn](https://open.bigmodel.cn/) |
| OpenAI | `OPENAI_API_KEY` | `gpt-4`, `gpt-4o`, `gpt-3.5-turbo` | api.openai.com | [platform.openai.com](https://platform.openai.com/) |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-3-opus-*`, `claude-3-sonnet-*` | api.anthropic.com | [console.anthropic.com](https://console.anthropic.com/) |
| Google | `GOOGLE_API_KEY` | `gemini-pro`, `gemini-1.5-pro` | — | [makersuite.google.com](https://makersuite.google.com/) |
| Alibaba Qwen | `DASHSCOPE_API_KEY` | `qwen-turbo`, `qwen-plus` | dashscope compatible-mode | [Alibaba docs](https://help.aliyun.com/document_detail/2712195.html) |
| DeepSeek | `DEEPSEEK_API_KEY` | `deepseek-chat`, `deepseek-coder` | api.deepseek.com | [platform.deepseek.com](https://platform.deepseek.com/) |
| Moonshot | — (UI input) | `moonshot-v1-8k`, `moonshot-v1-32k` | api.moonshot.cn | [platform.moonshot.cn](https://platform.moonshot.cn/) |
| Custom | — (UI input) | any | your OpenAI-compatible endpoint | — |

### Two Ways to Configure

1. **Environment variables (recommended for Docker)**: set `XXX_API_KEY` in `.env`; detected automatically on startup
2. **In the UI**: welcome page "Quick Connect" or the Config step; switch anytime

## Neo4j Database Configuration

### Docker Compose (default)

`docker-compose.yml` ships a Neo4j 5.13 service; the app connects over the internal network:

```
URI:      bolt://neo4j:7687   (internal address; no need to set NEO4J_URI in .env)
Username: neo4j
Password: password123         (controlled by NEO4J_AUTH)
```

Data persists in Docker volume `kg-neo4j-data`; `docker compose down` keeps it (only `down -v` removes it).

### Local Development

With a local Neo4j installed:

```
URI:      bolt://localhost:7687
Username: neo4j
Password: <your password>
```

Uncomment the `NEO4J_URI` lines in `.env`.

### Remote Neo4j

Point `NEO4J_URI` at a remote address (e.g. `bolt://db.example.com:7687` or a cloud instance like `neo4j+s://xxx.databases.neo4j.io`). Note that `bolt+s` / `neo4j+s` schemes require TLS on the Neo4j side.

> **First use**: Neo4j 5 requires changing the initial password. Log in at http://localhost:7474 and run:
> ```cypher
> ALTER CURRENT USER SET PASSWORD FROM 'password123' TO 'new_password';
> ```
> Then update `NEO4J_PASSWORD` in `.env` accordingly.

## Application Parameters

| Parameter | Env Variable | Default | Suggested Range | Impact |
|-----------|-------------|---------|-----------------|--------|
| Chunk size | `CHUNK_SIZE` | 2000 | 1000–4000 | Text per LLM call. Too large: missed entities, higher cost; too small: insufficient context |
| Min chunk | `CHUNK_MIN_SIZE` | 500 | 200–1000 | Tail chunks below this merge into the previous one |
| Temperature | `LLM_TEMPERATURE` | 0.1 | 0.0–0.3 | Low temperature recommended for extraction consistency |

## Tuning Tips

**When extraction quality is unsatisfactory, check in this order:**

1. **Use a stronger model** — `gpt-4o` / `glm-4-plus` / `deepseek-chat` (`-flash`/`-turbo`/`mini` tiers are cheaper but less accurate)
2. **Lower temperature** — `LLM_TEMPERATURE=0.05` for more deterministic output
3. **Tighten the schema** — fewer, clearer entity/relation types extract better; remove types that never appear in your documents
4. **Adjust chunking** — increase `CHUNK_SIZE` when entities span sentences; decrease for short documents
5. **Match languages** — for Chinese documents, prefer Chinese entity type names; avoid heavy mixing of English annotations

**Cost control:**

- Run bulk extraction with a `-flash` / `-turbo` tier model, then re-extract poor chunks with a strong model
- Larger `CHUNK_SIZE` reduces call count ( fuller input per call)
- Resume support: retries never re-bill successfully processed chunks
