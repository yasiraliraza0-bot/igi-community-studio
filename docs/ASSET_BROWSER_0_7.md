# Asset Browser — 0.7.0

The Asset Browser scans the selected workspace for common media extensions and displays a searchable catalog.

## Supported categories

- Images: PNG, JPG/JPEG, BMP, GIF, WEBP, TIF/TIFF
- Textures: DDS, TGA, KTX/KTX2, PVR, TEX, PCX
- Audio: WAV, MP3, OGG, FLAC, AIFF, MIDI
- 3D models: OBJ, FBX, glTF/GLB, DAE, 3DS, MD2, MD3

## Use

1. Open a workspace folder.
2. Choose Tools > Asset Browser or the Dashboard tile.
3. Press Scan Workspace.
4. Search by filename/path or filter by category.
5. Select an entry to see metadata and, where supported by Qt, an image preview.
6. Use Open Selected File to open the original with its associated desktop application.

## Accuracy and safety

- Extension-based categories are discovery hints, not proof of file format.
- Qt image plugins determine which image/texture files can be previewed. Proprietary texture formats may appear without a preview.
- Audio and model entries are cataloged but not decoded or played in this release.
- The scanner reads metadata only, does not extract or convert assets, and does not modify source files.
- Each scan is capped at 5,000 matching assets. Symlinks are skipped.
- Do not redistribute copyrighted game assets; share original tools and metadata instead.
