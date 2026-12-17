# IGI Community Studio

An independent, open-source desktop toolkit for exploring and creating community content for Project IGI 2.

> **Current development:** 0.3.0 — Universal Binary Research Lab  
> **Safety model:** Local, read-only analysis of source files.

This project is not affiliated with, endorsed by, or sponsored by the owners of Project IGI 2. It contains original tooling only and does not distribute game assets or copyrighted game data.

## Features in 0.3.0

- Dark PySide6 desktop interface.
- Browse a selected local folder.
- Inspect QVM and other binary files without relying on filename extensions.
- Common magic-byte signature hints (not full format validation).
- Formatted hex viewer with byte offsets and printable ASCII.
- Generic printable ASCII string extraction with offsets and live filtering.
- Compare two files by size, SHA-256, and first differing byte offsets.
- Export the latest inspection as JSON or TXT.
- Read-only analysis: source files are never modified.

**Limitations:** Signature matches are preliminary hints. String extraction only finds printable ASCII runs. It is not QVM decompilation, script decoding, or complete file-format identification. The hex view is limited to the first 64 KiB to keep the interface responsive.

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

Activate:

**Windows Command Prompt**
```bat
.venv\Scripts\activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

Install and launch:

```bash
python -m pip install -r requirements.txt
python main.py
```

Run tests (install development requirements first):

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
├── tests/
└── docs/
```

## Roadmap

- [x] 0.1.0 — Desktop shell and game-folder browser.
- [x] 0.2.0 — Hex preview and printable-string extraction.
- [x] 0.3.0 — Universal binary research, signatures, hex dump, comparison and report export.
- [ ] 0.4.0 — Persistent local analysis history, richer search and verified format plugins.
- [ ] 0.5.0 — Documented script-format research and editor foundations.
- [ ] Later — Asset catalog, mission/campaign authoring research, and mod packaging.

Roadmap items are goals, not existing capabilities. Undocumented formats will be researched and tested before any format-specific write support is considered.

## Contributing

Issues and pull requests are welcome. Please do not upload copyrighted game files. Include test fixtures only when you have permission to redistribute them. Keep original game files untouched by default.

## License

MIT License. See [LICENSE](LICENSE). Third-party dependencies retain their own licenses.
