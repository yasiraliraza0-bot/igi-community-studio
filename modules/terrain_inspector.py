"""Read-only inspection and validated TLM lightmap decoding for IGI 2.

The TLM layout follows the public IGI2_TLM 010 Editor template:
ILSF signature, fixed metadata, width/height DWORDs, then BGRA8888 pixels.
THM/TMM/OLM remain raw-only until their layouts are independently validated.
"""
import hashlib
import struct
from pathlib import Path

TERRAIN_EXTENSIONS = {".thm", ".tmm", ".tlm", ".olm"}
TLM_SIGNATURE = b"ILSF"
TLM_PIXEL_OFFSET = 48
MAX_TLM_DIMENSION = 8192
MAX_TLM_PIXELS = 32_000_000


def inspect_terrain_file(path, preview_bytes=512):
    path = Path(path)
    if path.suffix.casefold() not in TERRAIN_EXTENSIONS:
        raise ValueError("Unsupported terrain data extension.")
    if not path.is_file():
        raise FileNotFoundError(str(path))
    size = path.stat().st_size
    digest = hashlib.sha256()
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


def decode_tlm(path):
    """Return validated TLM metadata and raw BGRA8888 pixels.

    The parser requires exact file length and conservative allocation limits.
    It does not reinterpret the unknown metadata fields.
    """
    path = Path(path)
    if path.suffix.casefold() != ".tlm":
        raise ValueError("TLM decoder accepts .tlm files only.")
    data = path.read_bytes()
    if len(data) < TLM_PIXEL_OFFSET:
        raise ValueError("TLM file is shorter than its 48-byte header.")
    if data[:4] != TLM_SIGNATURE:
        raise ValueError("TLM signature mismatch (expected ILSF).")
    constant, = struct.unpack_from("<I", data, 4)
    timestamp = struct.unpack_from("<7I", data, 8)
    unknown, width, height = struct.unpack_from("<3I", data, 36)
    if width < 1 or height < 1 or width > MAX_TLM_DIMENSION or height > MAX_TLM_DIMENSION:
        raise ValueError(f"Invalid or unsupported TLM dimensions: {width} x {height}.")
    pixel_count = width * height
    if pixel_count > MAX_TLM_PIXELS:
        raise ValueError("TLM image exceeds the safe pixel-count limit.")
    expected_size = TLM_PIXEL_OFFSET + pixel_count * 4
    if len(data) != expected_size:
        raise ValueError(
            f"TLM size mismatch: header dimensions require {expected_size:,} bytes, "
            f"but file contains {len(data):,}."
        )
    return {
        "path": str(path.resolve()),
        "name": path.name,
        "width": width,
        "height": height,
        "pixel_format": "BGRA8888",
        "pixel_offset": TLM_PIXEL_OFFSET,
        "pixels": data[TLM_PIXEL_OFFSET:],
        "file_size": len(data),
        "metadata_constant": constant,
        "timestamp_words": timestamp,
        "unknown_metadata": unknown,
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
