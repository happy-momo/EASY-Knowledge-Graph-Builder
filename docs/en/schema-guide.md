# Schema Guide

> KG AI Builder schema guide — define a high-quality ontology

[Back to README](../../README.md) | [User Guide](user-guide.md) | [Configuration](configuration.md) | [Development](development.md)

---

## Table of Contents

- [YAML Syntax](#yaml-syntax)
- [Built-in Templates](#built-in-templates)
- [Full Examples](#full-examples)
- [Validation Rules](#validation-rules)
- [Common Mistakes](#common-mistakes)
- [Extraction Quality Tuning](#extraction-quality-tuning)

---

## YAML Syntax

A schema consists of `entities` (entity types) and `relationships` (relationship types).

```yaml
entities:
  - name: "Person"          # entity type name (required, becomes a node Label)
    properties:              # property list for this type (optional)
      - "name"
      - "age"

relationships:
  - head: "Person"          # head entity type (must be defined in entities)
    relation: "worksAt"     # relation name (becomes the edge type)
    tail: "Organization"    # tail entity type (must be defined in entities)
```

**Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `entities` | ✅ | Non-empty list; each entity must have `name` |
| `entities[].name` | ✅ | Type name. PascalCase English recommended (e.g. `Person`) |
| `entities[].properties` | ❌ | Property name list. Hints the LLM what to extract, not a hard constraint |
| `relationships` | ❌ | May be omitted (LLM discovers relations freely, less controllable) |
| `relationships[].head/relation/tail` | ✅ (within relationships) | head/tail must reference defined entity type names |

## Built-in Templates

Four templates ship with the app (one-click select in the Schema step):

| Template | Entity Types | Use Case |
|----------|-------------|----------|
| Person-Organization | Person, Organization, Department, Location, Project | HR, org structure analysis |
| Product Supply Chain | Product, Supplier, Manufacturer, Customer, Logistics, Warehouse | Supply chain analysis |
| Academic Papers | Paper, Author, Journal, Conference, Keyword, Institution | Literature analysis |
| Healthcare | Disease, Symptom, Drug, Treatment, Organ, Patient | Healthcare domain |

Templates are editable after selection — use them as starting points for custom schemas.

## Full Examples

### Example 1: Corporate org structure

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

### Example 2: Chinese concept knowledge base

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

> Chinese entity type names are fully supported — for Chinese documents they often extract better because the types match the source vocabulary.

### Example 3: Academic papers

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

Note `Keyword` has no `properties` — the property list is optional.

## Validation Rules

The app validates the schema on "Next" (`validate_schema`):

1. Schema must not be empty
2. Must contain an `entities` field as a non-empty list
3. Every entity must have a `name` field
4. Every relationship must have `head` / `relation` / `tail`
5. Relationship `head` and `tail` must reference entity types defined in `entities`

Validation errors are shown with specifics; fix them before proceeding.

## Common Mistakes

**Q: "Relationship references entity 'xxx' which does not exist"**
A `head`/`tail` spelling doesn't match an entity `name` (case-sensitive). Copy-paste names to stay consistent.

**Q: YAML parse failure**
Common causes: missing space after colon (`name:"Person"` ❌), tabs for indentation (spaces only), unquoted special characters. Validate syntax in any YAML linter first.

**Q: Extracted entity types fall outside the schema**
The LLM occasionally invents types. Fewer entity types and clearer `properties` hints mitigate this; manual review catches the rest.

**Q: Properties incomplete**
The `properties` list is a hint, not a constraint. If the document truly contains the info, a stronger model or lower temperature helps.

## Extraction Quality Tuning

1. **Moderate type granularity** — too few types (just `Entity`) leaves the LLM without guidance; too many (20+) interfere with each other. Rule of thumb: 3–8 entity types, 5–15 relations
2. **Consistent relation direction** — pick one of `Person worksAt Organization` vs `Organization employs Person`; the LLM follows consistent directionality better
3. **Self-loops are supported** — relations between entities of the same type (e.g. `Paper cites Paper`) work fine
4. **Small first** — test-extract one or two pages, check quality in review, tune the schema, then run everything
5. **Review as a safety net** — for high-stakes data use manual review mode and confirm items via the "Pending" filter
