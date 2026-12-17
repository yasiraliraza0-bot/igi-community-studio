# 0.6.0 Integrity & Research Tools

## Create an integrity manifest
Choose a workspace folder, then select Tools → Create integrity manifest. Save the JSON manifest somewhere safe. The tool records relative paths, file sizes and SHA-256 hashes for files up to 256 MiB each, with a 5,000-file limit.

## Verify a manifest
Select Tools → Verify integrity manifest and choose the saved JSON file. The report classifies entries as MATCH, CHANGED, MISSING, or UNSAFE PATH. Verification never repairs, replaces or deletes files.

## Export extracted strings
Inspect a file, open its String Explorer tab, then use Export strings as TXT or Export strings as CSV.

## Important
The manifest records the original workspace path. Verification expects the original folder to still exist at that location. Keep the manifest separate from the game folder when possible. The manifest is a checksum snapshot, not proof that a file is safe or trustworthy.
