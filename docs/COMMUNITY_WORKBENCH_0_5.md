# 0.5.0 Community Workbench Guide

## Dashboard
The Dashboard is the home page. It shows the selected workspace, saved analysis count, latest inspected file and quick links to the main tools.

## Workspace Explorer
Choose a folder to browse it. The selected folder is remembered on this computer. Use the search field to filter visible filenames. Double-click a file to inspect it. Right-click a file for inspect, reveal-folder and copy-path actions.

You can drag a folder onto the application to make it the workspace, or drag a file onto the application to inspect it.

## Duplicate Finder
The Duplicate Finder scans up to 500 files, skipping files larger than 64 MiB. It calculates SHA-256 fingerprints and groups files that have the same size and hash. It only reports matches; it never deletes or changes files.

## File Inventory
The inventory lists filename, relative path, extension and size. Use Export CSV to save the current inventory for spreadsheets or research notes.

## Batch Scan and History
Batch Scan creates local analysis reports for files in the selected workspace. Open Analysis History to search and reopen those reports.

## Safety and limitations
The application is read-only with respect to game files. Keep backups before using any separate third-party modding tool. The current inspector is format-agnostic and does not decode undocumented QVM structures.
