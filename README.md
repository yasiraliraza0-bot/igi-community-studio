# IGI Community Studio

An independent, open-source desktop toolkit for exploring and creating community content for Project IGI 2.

> **Current release:** 0.4.0 — Binary Workbench  
> **Safety model:** Local, read-only analysis of source files.

This project is not affiliated with, endorsed by, or sponsored by the owners of Project IGI 2. It contains original tooling only and does not distribute game assets or copyrighted game data.

## Features in 0.4.0

- Dark PySide6 desktop interface and local folder browser.
- Universal binary inspection; file extensions are not treated as proof of format.
- Preliminary magic-byte signature hints for selected common formats.
- Formatted hex viewer with byte offsets and printable ASCII.
- Printable ASCII string extraction and live filtering.
- Compare two files using size, SHA-256 and first differing byte offsets.
- Batch scan a selected folder: up to 500 files, each no larger than 64 MiB.
- Persistent local SQLite analysis history; search records and reopen reports.
- Export the latest analysis as JSON or TXT.
- Original source files are read-only and are never patched, replaced or deleted.

## Local data

Analysis history is stored in:

`%USERPROFILE%\\.igi_community_studio\\analysis_history.sqlite3`

This database stores report metadata and analysis results locally. It does not upload files or reports.

## Limitations

- Signature matches are preliminary hints, not full format validation.
- String extraction finds printable ASCII only; it does not decode Unicode strings or executable code.
- This is not QVM decompilation or undocumented script decoding.
- Hex previews are limited to the first 64 KiB.
- Batch scanning is limited to 500 files of at most 64 MiB each to avoid unbounded work.
- Large individual files may use substantial memory during analysis.

## Requirements

- Windows 10 or later (initial target).
- Python 3.10 or later.
- PySide6.

## Run from source

```bash
git clone https://github.com/yasiraliraza0-bot/igi-community-studio.git
cd igi-community-studio
python -m venv .venv
```

Activate in Windows Command Prompt:

```bat
.venv\\Scripts\\activate
```

Install and launch:

```bash
python -m pip install -r requirements.txt
python main.py
```

Run tests:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Project layout

```text
igi-community-studio/
├── main.py
├── requirements.txt
├── ui/
├── modules/
│   ├── qvm_inspector.py
│   └── analysis_history.py
├── tests/
└── docs/
```

## Roadmap

- [x] 0.1.0 — Desktop shell and game-folder browser.
- [x] 0.2.0 — Hex preview and printable-string extraction.
- [x] 0.3.0 — Universal binary analysis, signatures, comparison and report export.
- [x] 0.4.0 — Persistent local history, batch scanning and searchable reports.
- [ ] 0.5.0 — Verified format profiles, richer binary structure research and editor foundations.
- [ ] Later — Asset catalog, mission/campaign authoring research and mod packaging.

Roadmap items are goals, not existing capabilities. Undocumented formats will be researched and tested before any format-specific write support is considered.

## Contributing

Issues and pull requests are welcome. Do not upload copyrighted game files. Include test fixtures only when you have permission to redistribute them. Keep original game files untouched by default.

## License

MIT License. See [LICENSE](LICENSE). Third-party dependencies retain their own licenses.
