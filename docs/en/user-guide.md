# User Guide

> KG AI Builder user guide — from documents to a knowledge graph, step by step

[Back to README](../../README.md) | [Configuration](configuration.md) | [Schema Guide](schema-guide.md) | [Development](development.md)

---

## Table of Contents

- [Workflow Overview](#workflow-overview)
- [Step 1: Welcome & Quick Connect](#step-1-welcome--quick-connect)
- [Step 2: Schema Configuration](#step-2-schema-configuration)
- [Step 3: File Import](#step-3-file-import)
- [Step 4: Configure Connections](#step-4-configure-connections)
- [Step 5: Extraction](#step-5-extraction)
- [Step 6: Review & Save](#step-6-review--save)
- [Step 7: Complete & Export](#step-7-complete--export)
- [Common Questions](#common-questions)

---

## Workflow Overview

KG AI Builder uses a 7-step wizard. The step bar at the top is always visible, and **completed steps are clickable** to jump back:

```
Welcome → Schema → Files → Config → Extraction → Review → Complete
```

![Welcome page](../images/welcome.png)

---

## Step 1: Welcome & Quick Connect

The welcome page offers environment detection and quick connect:

- **Quick connect**: pick an LLM provider and enter your API Key on the left; enter the Neo4j password on the right. Both support instant "test connection"
- **API Key detection**: environment variables already set are scanned and shown with their prefix
- Connection info entered here is cached and reused in the Config step

Click "Start Building" to continue.

## Step 2: Schema Configuration

Define the ontology (entity types + relationship types) in one of three ways:

1. **Preset templates** — 4 built-in: Person-Organization, Product Supply Chain, Academic Papers, Healthcare
2. **Upload YAML** — upload a custom schema file
3. **Manual input** — edit YAML directly in the text area

After configuring, switch to the "Structure Graph" tab to preview the entity-relationship diagram.

![Schema page](../images/schema.png)

> See the [Schema Guide](schema-guide.md) for YAML syntax and tips.

## Step 3: File Import

Two import modes:

- **Single file upload** — PDF / DOCX / XLSX / TXT
- **Folder import** — enter a folder path on the server for batch import (recursive scan optional)

The file list below supports:

- **Search** by filename keyword
- **View chunks**: expand to inspect each text chunk and its size
- **Remove** individual files; "Clear all" requires a **second confirmation** (the button enters a confirm state, auto-resetting after 3 seconds)
- Statistics at the bottom: total files, chunks, size, and status distribution

![File import page](../images/import.png)

> Chunk size (500–4000 chars by default) affects extraction quality and cost — see [Configuration](configuration.md#application-parameters).

## Step 4: Configure Connections

Configure the LLM and Neo4j. Values entered on the welcome page are pre-filled from cache.

1. Select the LLM provider (6 presets + custom endpoint)
2. Enter API Key and model name
3. "Test LLM Connection" to verify
4. Fill in Neo4j URI / username / password
5. "Test Database Connection" to verify
6. Choose review mode: **auto save** or **manual review** (recommended)

![Config page](../images/config.png)

## Step 5: Extraction

Documents are chunked and triples are extracted via LLM chunk by chunk.

- **Live progress**: progress bar + processed count, triple count, average per chunk, elapsed & ETA
- **Recent triples**: latest results stream in real time
- **Abort job**: click "⏹ Stop Job" to safely stop — the current chunk finishes, progress is saved, nothing is lost
- **Failures don't halt the run**: a failed chunk is recorded and skipped (see the summary table when done)
- **Resume support**: interrupted runs prompt to resume; processed chunks are never re-imported or double-written

![Extraction page](../images/extraction.png)

After extraction, any failed chunks are listed in a **summary table** (file / chunk / error reason); if everything failed, troubleshooting hints are shown.

## Step 6: Review & Save

In manual review mode, confirm the extracted triples one by one.

![Review panel](../images/review.png)

### Filter & Search

- **Status filter**: All / Pending / Confirmed / Edited / Deleted pills
- **Search box**: fuzzy match on head entity, tail entity, or relation type (case-insensitive)
- Combinable: filter by status first, then search within
- One-click "Reset filter" when nothing matches
- Pagination caption shows the filtered count (e.g. "5 items")

### Per-item Actions

Each triple card offers three buttons:

- **✓ Confirm** — accept into the graph
- **Edit** — modify entity names/types, relation, and properties (supports adding property rows); status becomes "Edited"
- **✕ Delete** — mark as deleted, excluded from save

Every action shows a toast; filter and page are preserved so you can process similar items consecutively.

### Bulk Actions

- **Confirm all** — mark every pending item as confirmed (second confirmation shows the pending count)
- **Skip review** — accept all raw extraction results (second confirmation)
- **Finish review** — write confirmed/edited triples to Neo4j

## Step 7: Complete & Export

![Completion page](../images/complete.png)

### Statistics

Files, chunks, triples, and average throughput. If nothing was extracted, troubleshooting suggestions are shown (schema/document language mismatch, chunk size, model capability).

### Export

- **Download CSV** — UTF-8 BOM encoded, opens in Excel with correct Chinese characters; property columns serialized as JSON strings
- **Download JSON** — full triple structure (types and properties included)
- Timestamped filenames like `kg_triples_20261230_1430.csv`
- Data source is the current extraction first; after an app restart (empty memory) it automatically falls back to reading from Neo4j

### Knowledge Graph Preview

An interactive force-directed graph is embedded in the page — inspect results without switching to Neo4j Browser:

![Graph preview](../images/graph-preview.png)

- Nodes colored by entity type; drag to rearrange; hover for name and type
- Duplicate triples are deduplicated in the rendering
- Loads up to 200 relations by default (export reads up to 2000)
- For full exploration, open Neo4j Browser (http://localhost:7474) and run:

```cypher
MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 100
```

---

## Common Questions

**Q: I clicked Stop mid-run — is data lost?**
No. Stopping is safe: the current chunk finishes, progress is saved, and you'll be prompted to resume. Already-saved data is never written twice.

**Q: Why is the review page empty?**
Review reads from the current extraction. If the app was restarted, resume or re-run extraction first.

**Q: The exported CSV shows garbled Chinese in Excel?**
Use the "Download CSV" button on the completion page (includes UTF-8 BOM). CSVs exported without BOM may garble in Excel.

**Q: The graph preview is empty?**
The preview reads from Neo4j. Check the Neo4j connection in the Config step and make sure at least one save has completed.

**Q: How do I start over?**
Click "Start a New Task" on the completion page. Session state and caches are cleared (Neo4j data is untouched — clear the database separately if needed).
