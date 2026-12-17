# Binary Workbench 0.4.0

## Batch scanning

1. Choose a folder in the application.
2. Select **Batch Scan**.
3. The scanner recursively inspects up to 500 files no larger than 64 MiB.
4. Analysis records are written to the local SQLite database.
5. Cancel is available during scanning. Files are only opened for reading.

## Analysis history

Open **History** from the toolbar or Tools menu. Search by file path, SHA-256, or signature. Double-click a record to reopen the saved report. Clear History deletes only the local database records, not the original files.

## File comparison

Choose two files using **Compare**. The report includes sizes, SHA-256 hashes, whether the files are identical, and up to the first 100 differing byte offsets.

## Report export

Inspect a file and choose **Export**. JSON preserves the report fields; TXT creates a readable summary with the hex preview and extracted strings.

## Interpretation cautions

A file extension is only a name suffix. Magic-byte signatures are heuristics. A signature match does not establish that the entire file is valid or safe. Printable-string extraction is not decompilation. Treat unknown data as unknown until reliable format documentation or independently validated samples exist.
