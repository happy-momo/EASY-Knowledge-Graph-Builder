# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Knowledge graph interactive preview on the completion page (pyvis force-directed graph, nodes colored by entity type, drag & hover details)
- Triple export as CSV (UTF-8 BOM, Excel-friendly) and JSON with timestamped filenames
- Review panel: status filter pills (all / pending / confirmed / edited / deleted) and keyword search over entities and relations
- Failed-chunk summary table after extraction (file, chunk index, error reason) with troubleshooting hints when everything failed
- Extraction job abort support (`job_manager` + background worker), with progress preserved for later resume
- Friendly error message module shared across app and components (`utils/error_messages.py`)
- Real UI screenshots and `scripts/capture_screens.py` capture script

### Fixed

- Review panel "reset filter" now actually clears widget state (filter view could get stuck showing "no results")
- Progress checkpointing no longer re-imports already-processed chunks on resume

### Changed

- `progress_tracker.complete()` now resets status to IDLE after finishing; triples remain available in-session for review/export (database read-back is the fallback after restart)

## [0.2.0] - 2025-12

### Added

- One-command Docker Compose deployment including Neo4j (`docker compose up -d`)
- Bilingual README (English / 简体中文)
- Configuration caching between sessions
- Clickable step navigation bar (jump back to completed steps)

## [0.1.0] - 2025-11

### Added

- Initial release
- 7-step guided workflow: Welcome → Schema → Files → Config → Extraction → Review → Complete
- Schema definition via preset templates, YAML upload, or manual input, with structure graph preview
- LLM triple extraction with dual-route provider support (ZhipuAI / OpenAI / Anthropic / Google / Alibaba / DeepSeek)
- Neo4j storage with safe Cypher generation
- Auto and manual review modes
- Real-time progress tracking with resume support
- Document import: PDF / DOCX / XLSX / TXT, single file or folder batch

[Unreleased]: https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/happy-momo/EASY-Knowledge-Graph-Builder/releases/tag/v0.1.0
