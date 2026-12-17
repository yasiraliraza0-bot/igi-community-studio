# IGI Community Studio

> **Current release:** 0.37.0 — Scenery OBJ Import & Mesh Editing

An independent, open-source desktop toolkit for exploring and researching Project IGI 2 community files.

## New in 0.37.0

### Scenery Mesh Import in 3D Scene Editor
- Added import of converted Wavefront OBJ environment/scenery models into the standalone scene workspace.
- Displays imported triangle meshes in the existing perspective viewport alongside primitive scenery.
- Imported geometry is embedded in the `.igiscene` document, so reopening the scene does not depend on the original OBJ file.
- Position, rotation and scale properties apply to imported meshes; imported meshes can be selected, duplicated and deleted.
- OBJ parsing is bounded to 100,000 vertices and 100,000 triangles per import.
- This edits the Studio's own scenery workspace only. It does not open or write proprietary IGI 2 map files or alter combat/mission data.

> **Current release:** 0.37.0 — Scenery OBJ Import & Mesh Editing  
> **Safety model:** Local, read-only analysis of source files.

This project is not affiliated with, endorsed by, or sponsored by the owners of Project IGI 2. It contains original tooling only and does not distribute game assets or copyrighted game data.

## New in 0.36.0

### TLM Lightmap Decoder
- Added a strict read-only decoder for the documented IGI 2 `.tlm` layout: `ILSF` signature, fixed metadata, width/height fields and BGRA8888 pixel payload.
- Validates signature, dimensions, conservative allocation limits and exact payload length before constructing an image.
- Displays decoded TLM lightmaps inside Terrain Data Inspector and can export the preview as PNG.
- Does not modify the original `.tlm` file.
- `.thm`, `.tmm` and `.olm` remain raw-only. A lightmap is not a heightmap; native terrain geometry is not yet reconstructed.

## New in 0.35.0

### Terrain Data Inspector
- Added a dedicated inspector launched from Native Asset Workbench.
- Inventories `.thm`, `.tmm`, `.tlm` and `.olm` files under the configured game folder (up to 5,000 entries).
- Shows each file's extension, byte size, SHA-256, first 32 bytes and a 512-byte hex preview.
- Keeps source data read-only and explicitly labels the current output as raw inspection.
- Does not invent dimensions, height sample encodings, texture indices or lightmap pixel formats; a validated decoder is still required before terrain rendering/editing can be implemented.

## New in 0.34.0

### Native Environment Asset Workbench
- Added a dedicated workbench that scans the configured IGI 2 installation for clearly labelled environment/terrain MEF and MEX assets.
- Integrates with the separate community IGI2Conv executable; it does not bundle third-party binaries or game assets.
- Exports supported models to OBJ using the documented `igi2conv mef export INPUT -o OUTPUT` command.
- Writes converted files to a separate export directory, preserving the installed game files.
- Detects IGI2Conv beside the game, in common tools folders, or on PATH; manual executable selection is available.
- Uses argument-list subprocess execution (no shell command construction), a bounded conversion timeout, and checks that the expected output was created.

**Requirements and limits:** Download/build IGI2Conv separately from its upstream project and select `igi2conv.exe`. The workbench currently exports environment-labelled MEF/MEX assets only. It does not decode complete mission containers, reconstruct a full level, edit native map geometry, or write OBJ changes back into MEF. Converter compatibility varies by asset and must be verified on the user's installation. Original files are never overwritten.

## New in 0.33.0

### Automatic IGI 2 Installation Detection
- Mission Library now starts with the configured local game path: `C:\MagiPacks\Project IGI 2 - Covert Strike`.
- Automatically scans the installation when the configured folder exists.
- Keeps manual folder selection available if the game is moved or installed elsewhere.
- The scan remains read-only; compiled mission data is not decoded by this update.

## New in 0.32.0

### QSC Source Inspector
- Open readable `objects.qsc` or `mission.qsc` files directly from a selected mission in Mission Library.
- View source text in a read-only editor with line numbers, lightweight visual highlighting and find-next search.
- Display detected text encoding, file size, line count and SHA-256.
- Limit source previews to 2 MiB to keep memory use predictable on older PCs.
- Original mission files are never modified.

**Compatibility boundary:** highlighting is not a parser or validator. This does not decompile `objects.qvm`, reconstruct 3D geometry, or write changes back into the game.

## New in 0.31.0

### IGI 2 Mission Library

- Select an installed IGI 2 game folder or its `missions` folder.
- Scan nested mission folders and list folders containing recognized mission/object files.
- Show each mission folder, its group, and whether readable source or compiled object files are present.
- Inspect the selected mission's local folder path and file inventory.
- The browser is read-only and does not modify game files.

**Compatibility boundary:** this release does not decode compiled `objects.qvm`, render original IGI 2 maps, or edit native mission geometry. It inventories files only. The standalone 3D Scene Editor still uses `.igiscene` files. Native map support requires a validated parser and representative format documentation; the demo's readable `objects.qsc` is not proof that every stock mission has editable source.

## New in 0.30.0

### Standalone 3D Scene Editor

- Open the editor from Tools → 3D Scene Editor or press Ctrl+Shift+E.
- Work in a perspective 3D viewport with orbit, pan and zoom controls.
- Add box and plane primitives; select them from the viewport or scene hierarchy.
- Edit object names, position, rotation and scale.
- Duplicate and delete objects, then save and reopen `.igiscene` scene documents.
- Uses a lightweight Qt-painted viewport and the existing PySide6 dependency; no new package is required.

**Compatibility boundary:** this is a working standalone scene editor, not yet an IGI 2 native level editor. It does not import or export proprietary IGI 2 maps, QSC task trees, MEF/MEX models or game-ready levels. The viewport currently supports box and plane primitives only. Original game files remain untouched.

## New in 0.29.0

### Mission QA Review Board

- Track up to 500 manual test cases for each mission.
- Categorize checks as Functionality, Navigation, Visual, Audio, Performance, Compatibility or Other.
- Set severity to Low, Medium, High or Critical.
- Record status as Not Run, Passed, Failed or Blocked.
- Store expected results, observed results and review notes.
- Add, update and remove cases; view live totals by status.
- Save reviews as separate JSON documents and export them to CSV.
- Open the board for a selected mission from Visual Campaign Editor.

Review files are separate from mission-map JSON. This is a manual QA record keeper, not an automated game test runner.

## New in 0.28.0

### Tactical VGUI UI Refinement

- Restyled the application around the existing olive-charcoal palette and compact desktop-tool spacing.
- Added a consistent 16px monoline SVG icon set to toolbar actions, module categories and quick actions.
- Added a leading module-search icon and native clear control.
- Added font-family selection for technical headings, readable UI text and monospace path/status readouts, using installed fonts with system fallbacks.
- Replaced dashboard counters and system-boundary panels with real recent-analysis entries and direct actions for existing tools.
- Added a bottom status bar showing the active workspace, unconfigured game-target state and application readiness.
- Preserved existing module names and callbacks.

## New in 0.27.0

### IGI Field Workstation

- Introduced an original field-workstation identity using restrained olive, graphite and aged-brass accents.
- Added a dockable Operations panel with grouped module navigation and a separate local-files tab.
- Replaced the generic tool-list landing page with an operations desk showing actual workspace, saved-analysis and last-inspected-file data.
- Added persistent dock/window layout settings and a reset-layout command.
- Preserved existing analysis and creator-tool callbacks; no new game-format decoding is claimed.

## New in 0.25.0

### Advanced Mission Creation Suite — 10 additions
- Mission health report covering zone types, connections and objective progress.
- Directed connectivity audit showing reachable, unreachable and isolated zones.
- Objective coverage report with zone assignments and status totals.
- Non-destructive automatic zone layout with configurable grid columns.
- Independent mission-map variants that preserve the source document.
- Batch validation of mission JSON files in a selected folder.
- Side-by-side structural comparison of two mission maps.
- HTML mission dossier export with zones, connections and objectives.
- CSV export of batch validation results.
- Shared structural validation before analytics, comparison, layout and export operations.

The suite edits planning JSON only when the user explicitly saves a separate copy. It does not compile proprietary mission files or alter original game assets.

## New in 0.24.0

### Creator & Modding Toolkit — 10 additions
- Workspace scanner with SHA-256 inventory and file-type summary.
- Two-file asset comparison by size, extension and SHA-256.
- Batch filename rename planner with collision checks and preview before explicit apply.
- Workspace snapshot ZIP creation with per-file hashes.
- Snapshot integrity verification before restore.
- Safe restore into a new or empty destination folder.
- Mission asset dependency report with shared and missing references.
- Release checklist for documentation, license, changelog, manifest, tests and temporary files.
- Local project journal for decisions, TODOs, tests and release notes.
- Workspace portfolio report with file types and largest files.

All tools operate locally. Rename is the only feature that changes source filenames, and it requires a preview and confirmation. Snapshot restore never overwrites a non-empty destination.

## New in 0.23.0

### Campaign Readiness Dashboard
- Review map health and objective progress across every campaign mission.
- See mission readiness states: Map ready, In progress, Blocked or No map linked.
- Track total branches, linked maps, objective completion and per-mission progress.
- Inspect review notes and export the report to CSV.
- The dashboard reads linked mission maps only; it does not change campaign or mission files.

## New in 0.22.0

### Visual Mission Map Preview
- Select one mission in the interactive campaign graph and preview its linked mission map.
- View zone cards and their labeled connections in a read-only visual layout.
- Inspect objective titles, categories and statuses alongside the map.
- Clear status messages distinguish Ready, Missing, Invalid and Not linked maps.
- Preview reads and validates the linked JSON; it never edits or saves the source map.

## New in 0.21.0

### Campaign Mission Map Overview
- Audit every mission in a campaign from one read-only table.
- See linked map status: Ready, Missing, Invalid or Not linked.
- View each valid map's zone, objective and connection counts.
- Inspect the linked file path and validation message for each mission.
- Export the campaign-wide map audit to CSV.
- The audit reads mission planning JSON only and never modifies linked maps or original game files.

## New in 0.20.0

### Interactive Campaign Graph
- Drag mission cards to arrange the campaign visually.
- Ctrl-click two cards and create a labeled branch directly on the graph.
- Add and remove missions from the graph; removing a mission also removes its links but never deletes its mission-design file.
- Save custom node positions in the campaign JSON and restore them when reopened.
- Auto Arrange resets the graph to its generated layout.

## New in 0.19.0

### Visual Campaign Flowchart
- View campaign missions as connected cards with labeled branch arrows.
- Automatically arrange the graph from campaign links and mission order.
- Pan, zoom and fit the complete campaign graph.
- Export a scalable SVG flowchart for sharing or documentation.
- The graph is a visualization of campaign planning metadata, not an in-game campaign compiler.

## New in 0.18.0

### Connected Campaign & Mission Workflow
- Open a mission design directly from its campaign entry.
- Create a new mission map or edit an existing linked map from the campaign editor.
- Automatically attach a saved mission-map path to its campaign entry.
- Campaign validation now flags missing linked mission design files.
- Mission Editor Studio can load a supplied path and saves back to the current file by default.
- These are local planning documents; no proprietary game mission data is compiled or modified.

## New in 0.17.0

### Visual Campaign Editor
- Organize multiple mission design JSON files into one campaign plan.
- Set mission order, status, notes and optional mission-file references.
- Add conditional campaign branches between missions.
- Validate campaign references and export a Markdown campaign brief.
- Campaign files store planning metadata and references only; they do not compile or modify game missions.

## New in 0.16.0

### Mission Objectives & Templates
- Add structured primary, secondary, optional and narrative objectives.
- Track priority (Low, Normal, High) and status (Planned, In Design, Ready, Done).
- Link each objective to a mission zone or leave it unassigned.
- Edit, remove and export objectives to CSV.
- Export a Markdown mission brief containing zones, connections and objectives.
- Start from Linear, Branching or Exploration planning templates.
- Existing 0.15.0 mission-map JSON files remain compatible; missing objective lists are initialized when opened.
- All features create planning metadata only. They do not compile proprietary mission files or alter game assets.

## Existing features

- Universal binary inspector with metadata, hex preview and printable ASCII strings.
- File comparison, batch scanning, duplicate detection, CSV inventory and local research history.
- SHA-256 integrity manifests and verification.
- Asset Browser for common image, texture, audio and 3D model file extensions.
- Mod Project Builder with structured workspaces and safe ZIP export.
- Mission & Campaign Designer with objectives, story beats, conditional branches and Mermaid flowchart export.
- Mission Asset Workspace for per-mission references to local assets.
- Asset Library with tags, notes, search and collections.
- Mod Packaging Studio with generic manifests, dependencies, hashes and ZIP export.
- Community Mod Hub with local profiles, filters, favorites, JSON import/export and CSV export.
- Mission Editor Studio with draggable zones, labeled connections, JSON and SVG export.
- Visual Campaign Editor for multi-mission sequencing, branching, validation and campaign briefs, connected to Mission Editor Studio, with a visual campaign flowchart and SVG export.
- Mission QA Review Board for per-mission manual test cases, severity tracking, result notes, JSON persistence and CSV reports.

## Read-only design and accuracy
- Original source files are never patched, replaced or deleted.
- The app does not upload game files or reports.
- The binary inspector is generic research tooling, not QVM decompilation.
- Proprietary mission formats are not decoded or compiled.
- The Mod Hub is a local/offline catalog, not a hosted global directory.

## Run from source

Requirements: Windows 10 or later, Python 3.10+, and PySide6.

```bat
git clone https://github.com/yasiraliraza0-bot/igi-community-studio.git
cd igi-community-studio
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

Update an existing clone:

```bat
git pull origin main
.venv\Scripts\activate
python main.py
```

Run tests:

```bat
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Local data
Analysis history is stored under `%USERPROFILE%\.igi_community_studio\analysis_history.sqlite3`. Workspace preference is stored in local Qt application settings.

## Project layout
```text
igi-community-studio/
├── main.py
├── modules/
├── ui/
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

## Roadmap
- [x] 0.15.0 — Visual mission canvas, zones, labeled connections, JSON and SVG export.
- [x] 0.16.0 — Objective tracker, zone linking, starter templates, CSV and Markdown brief exports.
- [x] 0.17.0 — Campaign editor with mission sequencing, conditional branches and campaign brief export.
- [x] 0.18.0 — Open, create and edit linked mission maps directly from campaign entries; detect missing references.
- [x] 0.19.0 — Visual campaign graph with branch arrows, pan/zoom, fit-to-view and SVG export.
- [x] 0.20.0 — Drag-and-drop mission cards, direct graph connections, graph-based mission creation/removal and saved custom layouts.
- [x] 0.21.0 — Campaign-wide linked mission map audit, map statistics, validation status and CSV export.\n- [x] 0.22.0 — Read-only visual preview of linked mission maps from the campaign graph.\n- [x] 0.23.0 — Campaign readiness dashboard with map health, objective progress and CSV export.
- [x] 0.26.0 — Workbench UI overhaul: compact explorer, searchable tool list, recent analysis and reduced toolbar.\n- [x] 0.28.0 — Tactical VGUI UI Refinement: icon-led actions, font roles, functional workspace start page and status bar.\n- [x] 0.27.0 — IGI Field Workstation: grouped module navigation, dockable operations panel, operational overview and saved layout.\n- [x] 0.25.0 — Advanced Mission Creation Suite with health reports, connectivity and objective audits, auto-layout, variants, batch validation, map comparison and dossier exports.\n- [x] 0.24.0 — Ten-tool Creator & Modding Toolkit for workspace reports, asset comparison, batch rename, backups, dependency analysis, release readiness and project journaling.
- [x] 0.30.0 — Standalone 3D scene editor with perspective viewport, scene hierarchy, primitive creation, transforms and JSON scene persistence.
- [x] 0.31.0 — Read-only IGI 2 mission folder browser with source/compiled file inventory.
- [x] 0.32.0 — Read-only QSC source inspector with find-next, visual highlighting and file integrity metadata.
- [x] 0.33.0 — Mission Library automatic scan using the configured local installation path.
- [ ] Later — Research native IGI 2 level structures and build import/export only after validating real SDK samples and format documentation.

Roadmap items are goals, not existing capabilities. Undocumented formats will be researched and tested before any format-specific write support is considered.

## Contributing
Issues and pull requests are welcome. Do not upload copyrighted game files. Include test fixtures only when you have permission to redistribute them. Keep original game files untouched by default.

## License
MIT License. See [LICENSE](LICENSE). Third-party dependencies retain their own licenses.
