## 0.33.0 — Automatic IGI 2 Installation Detection

- Set the user's configured IGI 2 installation path as Mission Library's default location.
- Automatically scan the configured installation when the folder exists.
- Retain manual folder selection for moved or alternate installations.
- Keep mission discovery read-only; no compiled mission decoding or native map editing is claimed.

## 0.29.0 — Mission QA Review Board

- Added separate per-mission review documents with up to 500 manual test cases.
- Added test categories, severity levels and Not Run / Passed / Failed / Blocked states.
- Added expected-result, observed-result and notes fields for each case.
- Added case creation, editing, deletion and live status totals.
- Added JSON persistence and CSV export.
- Connected the review board to the selected mission in Visual Campaign Editor.
- Review records are stored separately from mission maps and never modify game files.

## 0.28.0 — Tactical VGUI UI Refinement

- Replaced generic typography with installed-font selection for technical headings, body UI and monospace readouts.
- Added a consistent 16px monoline SVG icon set to the toolbar, module groups, module entries and quick actions.
- Added search icon and native clear control to module search.
- Removed the boxed IGI badge and reduced header, toolbar and panel spacing.
- Replaced the previous landing-page metrics and filler panel with recent analysis and working quick-start actions.
- Added a bottom status bar with active workspace path, explicit unconfigured game-target state and readiness indicator.
- Preserved module names, callbacks, and existing tool dialogs.

## 0.27.0 — IGI Field Workstation

- Replaced the generic workbench shell with an original field-research workstation identity.
- Added an Operations dock with grouped module navigation and a dedicated local-files view.
- Rebuilt the landing page as an operations desk with live workspace, saved-analysis and last-inspected-file readouts.
- Added dock visibility, reset-layout and persistent window/dock state.
- Retained existing module callbacks and read-only source inspection behavior.

## 0.26.0 — Workbench UI Overhaul

- Replaced the welcome banner and numbered dashboard tile grid with a searchable tool list.
- Reorganized the main window into a compact workspace header, file explorer, tabbed work area and recent-analysis panel.
- Reduced the toolbar to frequent workspace and file-research actions; all existing tools remain available through the Tools menu and Start page.
- Replaced rounded promotional-card styling with a restrained slate workbench theme.
- Kept the existing file analysis, history, mission, campaign, asset and packaging handlers intact.

## 0.25.0 — Advanced Mission Creation Suite

- Added mission health report for zones, connections, zone types and objective progress.
- Added directed connectivity audit with reachable, unreachable and isolated zones.
- Added objective coverage report and assignment/status totals.
- Added configurable, non-destructive zone auto-layout and save-as workflow.
- Added independent mission-map variant creation.
- Added batch mission JSON validation with CSV export.
- Added structural comparison between mission maps.
- Added HTML mission dossier export.
- Added structural validation before analysis and export operations.
- Added tests for analytics, connectivity, non-destructive layout, validation, comparison and dossier export.

## 0.24.0 — Creator & Modding Toolkit

- Added workspace scanner and SHA-256 file inventory.
- Added two-asset size, extension and hash comparison.
- Added preview-first batch filename rename with collision detection.
- Added workspace ZIP snapshots with manifest hashes and integrity verification.
- Added restore to a new or empty folder only.
- Added mission asset dependency analysis with missing and shared references.
- Added release readiness checklist and Markdown export.
- Added local project journal.
- Added workspace portfolio report with file type totals and largest files.
- Added tests for scanning, comparison, rename, snapshot/restore, dependencies, checklist and journal.

## 0.23.0 — Campaign Readiness Dashboard

- Added campaign-wide map health and objective progress calculations.
- Added per-mission readiness states: Map ready, In progress, Blocked and No map linked.
- Added totals for mission maps, branches and completed objectives.
- Added a read-only dashboard and CSV export.
- Added tests for progress aggregation, missing maps, readiness states and CSV export.

# Changelog

## 0.22.0 — Visual Mission Map Preview

- Added a read-only visual preview for a selected campaign mission's linked map.
- Added a zone layout with map connections and connection labels.
- Added an objectives table showing title, category and status.
- Added clear Ready, Missing, Invalid and Not linked preview states.
- Added preview loading and validation helpers with tests for valid, missing, unlinked and invalid files.
- The preview never writes to the linked mission map or original game files.

## 0.21.0 — Campaign Mission Map Overview

- Added a read-only campaign-wide report for linked mission design maps.
- Added Ready, Missing, Invalid and Not linked map states.
- Added zone, objective and connection counts for valid linked maps.
- Added per-mission file path and validation details.
- Added CSV export for campaign map audits.
- Integrated the overview into Visual Campaign Editor.
- The report reads planning JSON only and does not modify linked maps or game files.

## 0.20.0 — Interactive Campaign Graph

- Replaced the read-only graph with draggable, selectable mission cards.
- Added graph-based mission creation and removal with confirmation.
- Added direct branch creation by selecting two mission cards and entering a condition.
- Added automatic edge updates while nodes move.
- Added persisted custom node positions in campaign JSON with coordinate validation.
- Added Auto Arrange to restore generated positions.
- Removing graph nodes removes campaign links only; referenced mission design files are not deleted.

## 0.19.0 — Visual Campaign Flowchart

- Added a dedicated campaign graph window with mission cards and conditional branch arrows.
- Added automatic graph layout based on campaign connections and mission order.
- Added pan, zoom and fit-to-view controls.
- Added SVG export for campaign flowcharts.
- Integrated the flowchart into Visual Campaign Editor.
- Flowchart visualizes planning metadata only; it does not compile in-game campaigns.

## 0.18.0 — Connected Campaign & Mission Workflow

- Added direct open of a selected campaign mission design.
- Added create/edit workflow for the selected campaign mission.
- Automatically records the saved mission-map path in the campaign entry.
- Campaign validation now reports missing linked mission design files.
- Mission Editor Studio supports programmatic loading of a campaign-linked map and remembers its current save path.
- No game-specific mission compilation or source-file modification is performed.

## 0.17.0 — Visual Campaign Editor

- Added campaign-level planning documents containing multiple mission references.
- Added mission ordering, status tracking and optional mission design JSON paths.
- Added conditional campaign branches with reference validation.
- Added campaign JSON save/load and Markdown brief export.
- Integrated the editor into the main menu, toolbar and dashboard.
- Clarifies that campaign data is planning metadata, not a compiled game campaign.

## 0.16.0 — Mission Objectives & Templates

- Added structured objectives with category, priority, status and optional zone assignment.
- Added objective create, edit, remove and CSV export workflows.
- Added Linear, Branching and Exploration mission map templates.
- Added Markdown mission brief export covering zones, connections and objectives.
- Added objective validation and a 200-objective limit.
- Kept 0.15.0 mission map JSON files backward compatible.
- Updated Mission Editor Studio controls and application version.

## 0.15.0 — Mission Editor Studio

- Added an interactive 2D mission-planning canvas with movable zones.
- Added zone types, editable notes, unique names and safe position limits.
- Added labeled connections between zones and automatic cleanup when a zone is removed.
- Added JSON save/load, map validation and standalone SVG export.
- Added limits and validation for up to 100 zones and 300 connections.
- Integrated Mission Editor Studio into the main menu, toolbar and dashboard.
- Clarifies that the canvas is a planning document, not a terrain editor or proprietary mission compiler.
