"""Read-only asset discovery for a local workspace."""
from pathlib import Path

ASSET_EXTENSIONS = {
    "image": {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp", ".tif", ".tiff"},
    "texture": {".dds", ".tga", ".ktx", ".ktx2", ".pvr", ".tex", ".pcx"},
    "audio": {".wav", ".mp3", ".ogg", ".flac", ".aiff", ".mid", ".midi"},
    "model": {".obj", ".fbx", ".gltf", ".glb", ".dae", ".3ds", ".md2", ".md3"},
}
MAX_ASSETS = 5000


def classify_asset(path: str | Path) -> str | None:
    """Return a broad media category based on extension, or None."""
    extension = Path(path).suffix.lower()
    for category, extensions in ASSET_EXTENSIONS.items():
        if extension in extensions:
            return category
    return None


def scan_assets(root: str | Path, limit: int = MAX_ASSETS) -> dict:
    """Catalog known media extensions without modifying files."""
    base = Path(root).resolve()
    if not base.is_dir():
        raise NotADirectoryError(str(base))
    if limit < 1:
        raise ValueError("limit must be positive")
    assets = []
    skipped = 0
    for path in base.rglob("*"):
        try:
            if path.is_symlink() or not path.is_file():
                continue
            category = classify_asset(path)
            if category is None:
                continue
            stat = path.stat()
            assets.append({
                "name": path.name, "path": str(path.resolve()),
                "relative_path": str(path.relative_to(base)),
                "category": category, "extension": path.suffix.lower(),
                "size": stat.st_size, "modified": stat.st_mtime,
            })
            if len(assets) >= limit:
                skipped += 1
                break
        except OSError:
            skipped += 1
    assets.sort(key=lambda item: (item["category"], item["relative_path"].casefold()))
    return {"root": str(base), "assets": assets, "count": len(assets), "skipped": skipped, "limit": limit}
