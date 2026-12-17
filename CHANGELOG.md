# Changelog

## 0.4.0 — Binary Workbench

- Added local SQLite analysis history.
- Added history search by file path, SHA-256 and signature.
- Added reopening saved analysis reports.
- Added recursive batch scanning with a 500-file cap and 64 MiB per-file cap.
- Added toolbar and menu shortcuts for scanning, history, comparison and export.
- Kept source-file operations read-only.
- Added automated tests for history persistence and existing binary-analysis helpers.
- Added a user guide at docs/BINARY_WORKBENCH.md.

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
