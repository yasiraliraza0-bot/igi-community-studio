# IGI Community Studio

An independent, open-source desktop toolkit for exploring and creating community content for Project IGI 2.

> **Status:** Early development — version 0.2.0  
> **Current focus:** Safe, read-only file exploration and binary inspection.

IGI Community Studio is not affiliated with, endorsed by, or sponsored by the owners of Project IGI 2. This repository contains original tooling only; it does not distribute game assets or copyrighted game data.

## Features in 0.2.0

- Dark desktop interface built with PySide6.
- Select a local game installation folder and browse files.
- Read-only inspection showing file size and SHA-256 digest.
- Hexadecimal preview with printable text.
- Generic printable ASCII string extraction with byte offsets.
- Separate Overview, Hex + Text, and Strings tabs.
- No patching, replacing, or deleting original game files.

**Important:** String extraction is generic binary analysis. It is not QVM decompilation or verified decoding of the undocumented QVM format.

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

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**
```bat
.venv\Scripts\activate.bat
```

Install and launch:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Project layout

```text
igi-community-studio/
├── main.py
├── requirements.txt
├── core/                 # Application services (planned)
├── ui/
│   ├── main_window.py
│   └── theme.py
├── modules/
│   └── qvm_inspector.py
├── plugins/              # Extension API (planned)
├── tests/
└── docs/
```

## Roadmap

- [x] 0.1.0 — Desktop shell, game-folder browser, read-only binary inspection.
- [x] 0.2.0 — Hex/text preview and generic printable-string extraction.
- [ ] 0.3.0 — Documented script-format research and editor foundations.
- [ ] 0.4.0 — Asset catalog and preview support for verified formats.
- [ ] 0.5.0 — Mission and campaign authoring research/prototypes.
- [ ] Later — Mod packaging, community library integrations, and investigation of multiplayer compatibility options.

Roadmap items are goals, not existing capabilities. Undocumented formats will be researched and tested before write support is added.

## Contributing

Issues and pull requests are welcome. Please:
1. Describe the game version and file type involved.
2. Do not upload copyrighted game files.
3. Include sample files only when you have the right to redistribute them.
4. Add tests for parsing or file-handling changes.
5. Keep original game files untouched by default.

## License

This project is released under the MIT License. See [LICENSE](LICENSE). Third-party dependencies retain their own licenses.
