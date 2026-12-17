# IGI Community Studio

An independent, open-source desktop toolkit for exploring and researching Project IGI 2 community files.

> **Current release:** 0.14.0 — Community Mod Hub  
> **Safety model:** Local, read-only analysis of source files.

This project is not affiliated with, endorsed by, or sponsored by the owners of Project IGI 2. It contains original tooling only and does not distribute game assets or copyrighted game data.

## Features in 0.14.0

### Workspace and interface
- Redesigned dark desktop UI with a dashboard, metric cards and quick-tool launcher.
- Workspace folder is remembered between launches.
- Explorer supports filename filtering, double-click inspection and a right-click context menu.
- Drag and drop a folder to open it, or a file to inspect it.
- Keyboard shortcuts for common operations.

### File research
- Universal binary inspection; file extensions are not treated as proof of format.
- Formatted hex viewer with byte offsets and printable ASCII.
- Printable ASCII string extraction with live filtering.
- Preliminary magic-byte signature hints for selected common formats.
- Compare two files using size, SHA-256 and first differing byte offsets.
- Batch scan a selected folder: up to 500 files, each no larger than 64 MiB.
- Exact duplicate finder using file size and SHA-256.
- File inventory with CSV export.
- Persistent local SQLite analysis history; search records and reopen reports.
- Export the latest analysis as JSON or TXT.
- Copy a file's SHA-256 fingerprint to the clipboard.
- Export extracted printable strings to TXT or CSV.
- Create SHA-256 integrity manifests for up to 5,000 files (maximum 256 MiB per file).
- Verify a saved manifest later to identify matching, changed, or missing files.

- Asset Browser catalogs common image, texture, audio and 3D model extensions (up to 5,000 assets per scan).
- Mod Project Builder creates structured mod workspaces with project metadata, documentation and dedicated asset/source folders.
- Project validation checks metadata and required folders; ZIP export packages only files inside the selected project.
- Mission & Campaign Designer builds fictional mission briefs, campaign order, objectives, story beats and conditional mission branches.
- Export campaign branching as Mermaid flowcharts (.mmd) or include branch links in Markdown briefs.
- Design documents can be saved as JSON, reopened for editing and exported as Markdown. This does not compile proprietary game mission files.\n
- Mission Asset Workspace links a saved campaign design to a local asset folder.
- Assign catalogued models, textures, images and audio references to individual missions.
- Save the mission-to-asset map as JSON, reopen it later and export a Markdown asset plan.
- Asset assignments are stored as relative paths; the workspace does not copy, convert or modify source assets.
- Asset Library stores tags, notes and named collections for reusable local asset research.
- Community Mod Hub stores local mod profiles with version, author, target, category, tags, description, homepage and project-folder references.
- Search and filter profiles; track Planned, Testing, Installed and Archived status; mark favorites.
- Import and merge JSON catalogs, save catalogs and export CSV. This is a local/offline catalog, not a hosted global directory.
- Mod Packaging Studio builds generic JSON release manifests with file sizes and SHA-256 fingerprints.
- Declares mod dependencies, validates missing/changed files and exports a ZIP containing the manifest and project files.
- Package output is generic community packaging only; it does not compile proprietary IGI formats.
- Image previews use formats supported by installed Qt image plugins; proprietary texture formats are listed even when no preview decoder is available.\n- Search and filter the catalog by filename/path and asset category; open selected files with the operating system.\n\n### Read-only design
- Original source files are never patched, replaced or deleted.
- Duplicate Finder reports matching files but never removes them.
- No game files or reports are uploaded by the app.

## Run from source

Requirements: Windows 10 or later, Python 3.10+, and PySide6.

\`\`\`bat
git clone https://github.com/yasiraliraza0-bot/igi-community-studio.git
cd igi-community-studio
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
\`\`\`

Run tests:

\`\`\`bat
python -m pip install -r requirements-dev.txt
python -m pytest
\`\`\`

## Local data

Analysis history is stored at:

\`%USERPROFILE%\\.igi_community_studio\\analysis_history.sqlite3\`

Workspace folder preference is stored in the user's local Qt application settings.

## Limits and accuracy

- Signature matches are preliminary hints, not full format validation.
- String extraction finds printable ASCII only; it does not decode Unicode strings or executable code.
- This is not QVM decompilation or undocumented script decoding.
- Hex previews are limited to the first 64 KiB.
- Batch scan, duplicate finder and inventory are limited to 500 files of at most 64 MiB each.
- Individual file inspection currently reads the file into memory; very large files may use substantial memory.
- Duplicate detection uses SHA-256 and file size as a practical fingerprint; no files are automatically changed.

## Project layout

\`\`\`text
igi-community-studio/
├── main.py
├── requirements.txt
├── ui/
│   ├── main_window.py
│   └── theme.py
├── modules/
│   ├── qvm_inspector.py\n│   ├── asset_catalog.py
│   └── analysis_history.py
├── docs/
├── tests/
└── README.md
\`\`\`

## Roadmap

- [x] 0.1.0 — Desktop shell and game-folder browser.
- [x] 0.2.0 — Hex preview and printable-string extraction.
- [x] 0.3.0 — Universal binary analysis, signatures, comparison and report export.
- [x] 0.4.0 — Persistent local history, batch scanning and searchable reports.
- [x] 0.5.0 — Dashboard redesign, workspace preferences, drag/drop, duplicate finder and CSV inventory.
- [x] 0.6.0 — SHA-256 integrity manifests, verification and string export.
- [x] 0.7.0 — Asset Browser and media catalog.
- [x] 0.8.0 — Mod Project Builder, project validation and safe ZIP packaging.
- [x] 0.9.0 — Mission & Campaign Designer with JSON save/load and Markdown export.\n- [x] 0.10.0 — Mission Asset Workspace with per-mission asset references and exportable plans.\n- [x] 0.11.0 — Asset Library with tags, notes, search, named collections and CSV export.
- [x] 0.12.0 — Mod Packaging Studio with manifests, dependency declarations, file integrity checks and ZIP export.
- [x] 0.13.0 — Mission Flow Designer with conditional branches, reference validation and Mermaid flowchart export.
- [x] 0.14.0 — Community Mod Hub with searchable local profiles, filters, favorites, status tracking and JSON/CSV exchange.
- [ ] Later — Format research, richer preview workflows and mod packaging improvements.

Roadmap items are goals, not existing capabilities. Undocumented formats will be researched and tested before any format-specific write support is considered.

## Contributing

Issues and pull requests are welcome. Do not upload copyrighted game files. Include test fixtures only when you have permission to redistribute them. Keep original game files untouched by default.

## License

MIT License. See [LICENSE](LICENSE). Third-party dependencies retain their own licenses.
