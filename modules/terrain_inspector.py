"""Read-only structural inspection for IGI 2 terrain/lightmap data.

No undocumented binary layout is assumed. The inspector reports file metadata,
a bounded hex preview and a SHA-256 fingerprint until a validated decoder exists.
"""
import hashlib
from pathlib import Path

TERRAIN_EXTENSIONS = {".thm", ".tmm", ".tlm", ".olm"}


def inspect_terrain_file(path, preview_bytes=512):
    path = Path(path)
    if path.suffix.casefold() not in TERRAIN_EXTENSIONS:
        raise ValueError("Unsupported terrain data extension.")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    size = path.stat().st_size
    digest = hashlib.sha256()
    preview = b""
    with path.open("rb") as stream:
        preview = stream.read(max(0, min(int(preview_bytes), 4096)))
        digest.update(preview)
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    rows = []
    for offset in range(0, len(preview), 16):
        chunk = preview[offset:offset + 16]
        hex_part = " ".join(f"{byte:02X}" for byte in chunk)
        ascii_part = "".join(chr(byte) if 32 <= byte < 127 else "." for byte in chunk)
        rows.append(f"{offset:08X}  {hex_part:<47}  {ascii_part}")
    return {
        "name": path.name,
        "path": str(path.resolve()),
        "extension": path.suffix.casefold(),
        "size": size,
        "sha256": digest.hexdigest(),
        "preview_bytes": len(preview),
        "hex_dump": "\n".join(rows) or "(empty file)",
        "header_hex": preview[:32].hex(" ").upper(),
    }


def scan_terrain_files(root, limit=5000):
    root = Path(root).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    found = []
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.casefold() in TERRAIN_EXTENSIONS:
            try:
                found.append((path, path.stat().st_size))
            except OSError:
                continue
            if len(found) >= limit:
                break
    return sorted(found, key=lambda row: str(row[0]).casefold())
