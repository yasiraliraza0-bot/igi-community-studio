"""Read-only binary inspection helpers for QVM and other files."""
import hashlib
from pathlib import Path


def extract_strings(data: bytes, min_length: int = 4, limit: int = 500) -> list[dict]:
    """Return printable ASCII runs with their byte offsets.

    This is generic string extraction, not QVM decompilation or decoding.
    """
    found = []
    start = None
    current = bytearray()

    for offset, value in enumerate(data):
        if 32 <= value <= 126:
            if start is None:
                start = offset
            current.append(value)
        else:
            if start is not None and len(current) >= min_length:
                found.append({"offset": start, "text": current.decode("ascii")})
                if len(found) >= limit:
                    return found
            start = None
            current.clear()

    if start is not None and len(current) >= min_length and len(found) < limit:
        found.append({"offset": start, "text": current.decode("ascii")})
    return found


def inspect_file(path: str | Path, preview_bytes: int = 256) -> dict:
    """Read a file and return safe metadata, a hex preview, and readable strings."""
    file_path = Path(path)
    data = file_path.read_bytes()
    preview = data[:preview_bytes]
    return {
        "name": file_path.name,
        "size": len(data),
        "header_hex": preview.hex(" ").upper(),
        "header_text": "".join(chr(b) if 32 <= b < 127 else "." for b in preview),
        "sha256": hashlib.sha256(data).hexdigest(),
        "strings": extract_strings(data),
    }
