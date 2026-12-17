"""Read-only binary inspection helpers for QVM and other files."""
import hashlib
from pathlib import Path

def inspect_file(path: str | Path, preview_bytes: int = 256) -> dict:
    file_path = Path(path)
    data = file_path.read_bytes()
    preview = data[:preview_bytes]
    return {
        "name": file_path.name,
        "size": len(data),
        "header_hex": preview.hex(" ").upper(),
        "header_text": "".join(chr(b) if 32 <= b < 127 else "." for b in preview),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
