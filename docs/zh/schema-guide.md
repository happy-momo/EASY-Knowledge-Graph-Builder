# Schema 编写教程

> KG AI Builder Schema 教程 — 定义高质量的本体结构

[返回 README](../../README.zh-CN.md) | [用户手册](user-guide.md) | [配置指南](configuration.md) | [开发者指南](development.md)

---

## 目录

- [YAML 语法](#yaml-语法)
- [内置模板](#内置模板)
- [完整示例](#完整示例)
- [校验规则](#校验规则)
- [常见错误](#常见错误)
- [抽取质量调优](#抽取质量调优)

---

## YAML 语法

Schema 由两部分组成：`entities`（实体类型）与 `relationships`（关系类型）。

```yaml
entities:
  - name: "Person"          # 实体类型名（必填，入库后为节点 Label）
    properties:              # 该类型实体的属性列表（可选）
      - "name"
      - "age"

relationships:
  - head: "Person"          # 头实体类型（必须已在 entities 中定义）
    relation: "worksAt"     # 关系名（入库后为边的类型）
    tail: "Organization"    # 尾实体类型（必须已在 entities 中定义）
```

**字段说明：**

| 字段 | 必填 | 说明 |
|------|------|------|
| `entities` | ✅ | 非空列表，每个实体必须含 `name` |
| `entities[].name` | ✅ | 类型名。建议 PascalCase 英文（如 `Person`），LLM 按此归类实体 |
| `entities[].properties` | ❌ | 属性名列表。提示 LLM 抽取哪些属性，不强制约束 |
| `relationships` | ❌ | 可省略（省略时 LLM 自由发现关系，但可控性下降） |
| `relationships[].head/relation/tail` | ✅（在 relationships 内） | head/tail 必须引用已定义的实体类型名 |

## 内置模板

应用内置 4 套模板（Schema 步骤一键选择）：

| 模板 | 实体类型 | 适用场景 |
|------|---------|---------|
| 人员组织关系 | Person, Organization, Department, Location, Project | 企业人事、组织架构分析 |
| 产品供应链 | Product, Supplier, Manufacturer, Customer, Logistics, Warehouse | 供应链分析 |
| 学术论文引用 | Paper, Author, Journal, Conference, Keyword, Institution | 学术文献分析 |
| 医疗健康知识 | Disease, Symptom, Drug, Treatment, Organ, Patient | 医疗健康领域 |

模板可在选择后继续手动编辑，作为自定义 Schema 的起点。

## 完整示例

### 示例 1：企业组织架构

```yaml
entities:
  - name: "Person"
    properties:
      - "name"
      - "title"
      - "email"
  - name: "Department"
    properties:
      - "name"
      - "budget"
  - name: "Project"
    properties:
      - "name"
      - "status"

relationships:
  - head: "Person"
    relation: "belongs_to"
    tail: "Department"
  - head: "Person"
    relation: "leads"
    tail: "Project"
  - head: "Project"
    relation: "owned_by"
    tail: "Department"
```

### 示例 2：中文概念知识库

```yaml
entities:
  - name: "技术"
    properties:
      - "名称"
      - "全称"
  - name: "领域"
    properties:
      - "名称"

relationships:
  - head: "技术"
    relation: "包含"
    tail: "技术"
  - head: "技术"
    relation: "应用于"
    tail: "领域"
```

> 实体类型名可以使用中文——与中文文档配合时抽取效果通常更好，因为类型与原文词汇一致。

### 示例 3：学术论文

```yaml
entities:
  - name: "Paper"
    properties:
      - "title"
      - "year"
  - name: "Author"
    properties:
      - "name"
      - "affiliation"
  - name: "Keyword"

relationships:
  - head: "Author"
    relation: "wrote"
    tail: "Paper"
  - head: "Paper"
    relation: "cites"
    tail: "Paper"
  - head: "Paper"
    relation: "has_keyword"
    tail: "Keyword"
```

注意 `Keyword` 没有 `properties`——属性列表是可选的。

## 校验规则

应用在「下一步」时自动校验 Schema，规则如下（`validate_schema`）：

1. Schema 不能为空
2. 必须包含 `entities` 字段且为非空列表
3. 每个实体必须包含 `name` 字段
4. 每条关系的 `head` / `relation` / `tail` 三个字段必须齐全
5. 关系的 `head` 和 `tail` 必须引用 `entities` 中已定义的类型名

校验失败会显示具体错误信息，修复后才能进入下一步。

## 常见错误

**Q: 提示「关系引用的实体 'xxx' 不存在」**
关系中的 `head`/`tail` 拼写与实体 `name` 不一致（大小写敏感）。复制粘贴实体名保证一致。

**Q: YAML 解析失败**
常见原因：冒号后缺空格（`name:"Person"` ❌）、缩进用 Tab（必须用空格）、字符串含特殊字符未加引号。粘贴到任意 YAML 校验器先验证语法。

**Q: 抽取结果里实体类型超出 Schema**
LLM 偶尔会创造 Schema 外的类型。减少实体类型数量、在 properties 中给出更明确的提示可缓解；审核环节可人工修正。

**Q: 属性抽不全**
`properties` 列表只是提示而非硬约束。在文档确实包含该信息的前提下，换更强的模型或降低温度会有改善。

## 抽取质量调优

1. **类型粒度适中** — 类型太少（如只有 `Entity`）会让 LLM 失去归类依据；太多（20+）会互相干扰。经验值 3–8 个实体类型、5–15 条关系
2. **关系方向要明确** — `Person worksAt Organization` 和 `Organization employs Person` 选一个，LLM 对方向一致的关系学习更好
3. **自环关系允许** — 同类型实体间的关系（如 `Paper cites Paper`）完全支持
4. **先小后大** — 用一两页文档试抽，在审核页检查质量，调好 Schema 再跑全量
5. **配合审核** — 高质量要求场景使用人工审核模式，筛选「待审核」逐条确认
