# 配置指南

> KG AI Builder 配置指南 — 环境变量、LLM 服务商、Neo4j 与应用参数

[返回 README](../../README.zh-CN.md) | [用户手册](user-guide.md) | [Schema 教程](schema-guide.md) | [开发者指南](development.md)

---

## 目录

- [环境变量总表](#环境变量总表)
- [LLM 服务商配置](#llm-服务商配置)
- [Neo4j 数据库配置](#neo4j-数据库配置)
- [应用参数](#应用参数)
- [调优建议](#调优建议)

---

## 环境变量总表

`.env.example` 的全部键位（复制为 `.env` 后修改）：

| 环境变量 | 必填 | 默认值 | 说明 |
|---------|------|--------|------|
| `ZHIPU_API_KEY` | 二选一* | — | 智谱AI API Key |
| `OPENAI_API_KEY` | 二选一* | — | OpenAI API Key |
| `ANTHROPIC_API_KEY` | 二选一* | — | Anthropic Claude API Key |
| `GOOGLE_API_KEY` | 二选一* | — | Google Gemini API Key |
| `DASHSCOPE_API_KEY` | 二选一* | — | 阿里云通义千问 API Key |
| `DEEPSEEK_API_KEY` | 二选一* | — | DeepSeek API Key |
| `NEO4J_AUTH` | Docker 用 | `neo4j/password123` | Neo4j 容器初始化认证（`user/password` 格式） |
| `NEO4J_USER` | 否 | `neo4j` | 应用连接 Neo4j 用户名 |
| `NEO4J_PASSWORD` | 否 | `password123` | 应用连接 Neo4j 密码 |
| `NEO4J_URI` | 本地开发 | `bolt://neo4j:7687` | Neo4j 连接地址（本地开发用 `bolt://localhost:7687`） |
| `CHUNK_SIZE` | 否 | `2000` | 文本分块最大字符数 |
| `CHUNK_MIN_SIZE` | 否 | `500` | 文本分块最小字符数 |
| `LLM_TEMPERATURE` | 否 | `0.1` | LLM 生成温度（0.0–1.0） |

> \* LLM Key 至少配置一个即可；也可不配置环境变量，改为在 Web 界面中输入（仅当前会话有效，不持久化到服务器磁盘之外的任何位置）。

## LLM 服务商配置

KG AI Builder 采用**双路由架构**自动适配不同厂商的 API 格式：

- **路径 A（OpenAI 兼容）**：智谱AI、阿里云、DeepSeek、Moonshot、自定义端点 → 使用 `ChatOpenAI + base_url`
- **路径 B（LangChain 原生）**：OpenAI / Anthropic / Google → 使用对应原生客户端

### 预设服务商列表

| 服务商 | 环境变量 | 示例模型 | API 端点 | 注册地址 |
|--------|---------|---------|---------|---------|
| 智谱AI | `ZHIPU_API_KEY` | `glm-4`, `glm-4-flash` | open.bigmodel.cn | [open.bigmodel.cn](https://open.bigmodel.cn/) |
| OpenAI | `OPENAI_API_KEY` | `gpt-4`, `gpt-4o`, `gpt-3.5-turbo` | api.openai.com | [platform.openai.com](https://platform.openai.com/) |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-3-opus-*`, `claude-3-sonnet-*` | api.anthropic.com | [console.anthropic.com](https://console.anthropic.com/) |
| Google | `GOOGLE_API_KEY` | `gemini-pro`, `gemini-1.5-pro` | — | [makersuite.google.com](https://makersuite.google.com/) |
| 阿里云千问 | `DASHSCOPE_API_KEY` | `qwen-turbo`, `qwen-plus` | dashscope compatible-mode | [阿里云文档](https://help.aliyun.com/document_detail/2712195.html) |
| DeepSeek | `DEEPSEEK_API_KEY` | `deepseek-chat`, `deepseek-coder` | api.deepseek.com | [platform.deepseek.com](https://platform.deepseek.com/) |
| Moonshot | —（界面输入） | `moonshot-v1-8k`, `moonshot-v1-32k` | api.moonshot.cn | [platform.moonshot.cn](https://platform.moonshot.cn/) |
| 自定义 | —（界面输入） | 任意 | 自填 OpenAI 兼容端点 | — |

### 两种配置方式

1. **环境变量（推荐 Docker 部署）**：`.env` 中设置 `XXX_API_KEY`，启动后自动检测并填入
2. **界面输入**：欢迎页「快速连接」或配置步骤手动填写，支持随时更换

## Neo4j 数据库配置

### Docker Compose 部署（默认）

`docker-compose.yml` 已内置 Neo4j 5.13 服务，应用通过内部网络连接：

```
URI:      bolt://neo4j:7687   （容器内部地址，.env 无需设置 NEO4J_URI）
用户名:   neo4j
密码:     password123         （由 NEO4J_AUTH 控制）
```

数据持久化在 Docker 卷 `kg-neo4j-data` 中，`docker compose down` 不会丢失（`down -v` 才会）。

### 本地开发

本机已装 Neo4j 时：

```
URI:      bolt://localhost:7687
用户名:   neo4j
密码:     <你的密码>
```

在 `.env` 中取消注释 `NEO4J_URI` 等三行即可。

### 远程 / 自建 Neo4j

将 `NEO4J_URI` 指向远程地址（如 `bolt://db.example.com:7687` 或 `neo4j+s://xxx.databases.neo4j.io` 云实例）。注意 `bolt+s` / `neo4j+s` scheme 需要 Neo4j 侧配置 TLS。

> **首次使用**：Neo4j 5 默认要求修改初始密码。访问 http://localhost:7474 登录后执行：
> ```cypher
> ALTER CURRENT USER SET PASSWORD FROM 'password123' TO '新密码';
> ```
> 然后同步修改 `.env` 中的 `NEO4J_PASSWORD`。

## 应用参数

| 参数 | 环境变量 | 默认 | 范围建议 | 影响 |
|------|---------|------|---------|------|
| 分块大小 | `CHUNK_SIZE` | 2000 | 1000–4000 | 单次 LLM 调用的文本量。太大易漏抽、成本高；太小上下文不足 |
| 最小分块 | `CHUNK_MIN_SIZE` | 500 | 200–1000 | 低于此长度的尾块并入前块，避免碎片块 |
| LLM 温度 | `LLM_TEMPERATURE` | 0.1 | 0.0–0.3 | 抽取任务建议低温度提高一致性 |

## 调优建议

**抽取质量不理想时，按以下顺序排查：**

1. **换更强的模型** — `gpt-4o` / `glm-4-plus` / `deepseek-chat`（`-flash`/`-turbo`/`mini` 系列便宜但抽取准确率低）
2. **降低温度** — `LLM_TEMPERATURE=0.05` 增加输出确定性
3. **收紧 Schema** — 实体/关系类型越明确，抽取越准确；删除文档中不会出现的类型
4. **调整分块** — 实体跨句频繁出现时增大 `CHUNK_SIZE`；文档很短时减小
5. **检查语言匹配** — 中文文档配中文实体类型描述，Schema 中不要混用过多英文说明

**成本控制：**

- 优先用 `-flash` / `-turbo` 级模型跑全量，再用强模型重抽质量差的分块
- `CHUNK_SIZE` 增大可减少调用次数（单次输入更饱满）
- 利用断点续传：失败重试不会重复计费已成功的分块
