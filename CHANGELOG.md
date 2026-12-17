## 0.14.0 — Community Mod Hub\n\n- Added local mod profiles with version, author, target, category, tags, description, homepage and project-folder metadata.\n- Added searchable catalog with category, status and favorites filters.\n- Added profile creation, editing, removal and local project/homepage opening.\n- Added JSON save/load, duplicate-aware catalog merge and CSV export.\n- Catalog stores metadata only; it does not install mods or modify original game files.\n- Added automated tests for profile operations, filtering, persistence, duplicate handling and validation.\n\n## 0.13.0 — Mission Flow Designer

- Expanded mission design documents with conditional links between campaign missions.
- Added validation for unknown mission references, malformed links and duplicate branches.
- Added Mermaid flowchart export with a sequential fallback when no branches are defined.
- Added branching flow information to Markdown design briefs.
- Kept older design documents compatible by treating a missing flow field as an empty branch list.
- Added tests for branch validation, malformed entries and flowchart export.

## 0.12.0 — Mod Packaging Studio\n\n- Added generic JSON release manifests with title, version, author, target and description.\n- Added dependency declarations with optional minimum versions.\n- Added per-file size and SHA-256 fingerprints.\n- Added validation for missing/changed files, duplicate paths and unsafe relative paths.\n- Added release ZIP export with an embedded manifest; source project files are not modified.\n- Added automated tests for manifest round-trips, change detection, traversal rejection and ZIP contents.\n- Clarifies that packaging is generic and does not compile proprietary IGI formats.\n\n## 0.11.0 — Asset Library & Collections\n\n- Added a reusable local asset library built from the existing read-only catalog scanner.\n- Added per-asset tags and notes with filename/path/category/tag search.\n- Added named collections for reusable asset groups.\n- Added JSON save/load and CSV export.\n- Added validation for relative paths and collection references.\n- Added automated tests for tagging, search, collections and persistence.\n\n## 0.10.0 — Mission Asset Workspace\n\n- Added a workspace that links saved campaign designs to local asset folders.\n- Added per-mission references for catalogued models, textures, images and audio.\n- Added JSON save/load and Markdown asset-plan export.\n- Validates relative paths and rejects assignments outside the chosen asset root.\n- Source assets remain read-only and are never copied or modified.\n- Added automated tests for assignment, persistence, export and path safety.\n\n## 0.9.0 — Mission & Campaign Designer

- Added a planning interface for fictional mission and campaign concepts.
- Supports campaign order, mission objectives, setting summaries and narrative beats.
- Added validated JSON save/load and Markdown design-brief export.
- Added automated tests for document creation, limits, round-trip loading and export.
- Clearly labels output as planning documents, not compiled IGI mission files.

## 0.8.0 — Mod Project Builder

- Added a guided project creator with name, author, description, target game and tags.
- Generates project metadata, README, gitignore and organized asset/source folders.
- Added project validation for metadata and required folder structure.
- Added ZIP packaging that includes only files inside the chosen project directory.
- Original game files remain outside the project and are never modified.
- Added automated tests for creation, overwrite protection, validation and packaging.

## 0.7.0 — Asset Browser & Media Catalog\n\n- Added read-only cataloging for common image, texture, audio and 3D model extensions.\n- Added category filtering and filename/path search.\n- Added image previews where installed Qt image plugins support the format.\n- Added asset metadata and open-selected-file action.\n- Added a 5,000-entry scan cap and symlink avoidance.\n- Added tests for classification and read-only catalog behavior.\n\n# Changelog

## 0.6.0 — Integrity & Research Tools

- Added SHA-256 integrity manifest creation and verification.
- Added safe path validation during manifest verification.
- Added TXT and CSV export for extracted printable strings.
- Added integrity tools to the dashboard, toolbar and Tools menu.
- Added automated tests for changed, missing and matching files.

## 0.5.0 — Community Workbench

- Rebuilt the main interface with a dashboard, metric cards and quick-tool tiles.
- Added persistent workspace-folder preference.
- Added filename filtering to the workspace explorer.
- Added file context menu, open-containing-folder and copy-path actions.
- Added drag-and-drop for folders and files.
- Added keyboard shortcuts.
- Added exact duplicate finder using SHA-256 and file size.
- Added file inventory with CSV export.
- Added SHA-256 copy action.
- Preserved binary inspection, comparison, batch scanning, report export and local history.
- Updated the dark visual theme and documentation.

## 0.4.0 — Binary Workbench

- Added local SQLite analysis history.
- Added batch folder scanning.
- Added file comparison and report export.
- Expanded tests and documentation.

## 0.3.0 — Universal Binary Research Lab

- Added common magic-byte signature hints.
- Added formatted hex output with offsets and ASCII.
- Added file comparison and JSON/TXT report export.
- Added generic printable ASCII string extraction and filtering.

## 0.2.0

- Added printable string extraction with offsets.
- Added separate Overview, Hex + Text and Strings tabs.

## 0.1.0

- Initial PySide6 desktop shell.
- Local folder browsing.
- Read-only file metadata and binary preview.
