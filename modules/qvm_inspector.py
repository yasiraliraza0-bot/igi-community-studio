"""Read-only, format-agnostic binary analysis helpers."""
import hashlib
from pathlib import Path


KNOWN_SIGNATURES = (
    (b"MZ", "Windows executable (PE/DOS header)"),
    (b"PK\x03\x04", "ZIP archive or ZIP-based container"),
    (b"\x7fELF", "ELF executable or shared object"),
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"GIF87a", "GIF image"),
    (b"GIF89a", "GIF image"),
    (b"RIFF", "RIFF container (format depends on bytes 8–11)"),
    (b"OggS", "Ogg media container"),
    (b"ID3", "MP3 audio with ID3 metadata"),
)


def identify_signature(data: bytes) -> str:
    """Identify a few common magic-byte signatures; never infer from extension."""
    for signature, description in KNOWN_SIGNATURES:
        if data.startswith(signature):
            if signature == b"RIFF" and len(data) >= 12:
                subtype = data[8:12].decode("ascii", errors="replace")
                return f"{description}: {subtype}"
            return description
    return "Unknown signature — no built-in match"


def extract_strings(data: bytes, min_length: int = 4, limit: int = 2000) -> list[dict]:
    """Extract printable ASCII runs and their byte offsets."""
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


def make_hex_dump(data: bytes, limit: int = 65536, width: int = 16) -> str:
    """Format bytes as offset, hexadecimal bytes, and printable ASCII columns."""
    shown = data[:limit]
    lines = []
    for offset in range(0, len(shown), width):
        chunk = shown[offset:offset + width]
        hex_part = " ".join(f"{value:02X}" for value in chunk)
        ascii_part = "".join(chr(value) if 32 <= value <= 126 else "." for value in chunk)
        lines.append(f"{offset:08X}  {hex_part:<{width * 3 - 1}}  |{ascii_part}|")
    if len(data) > limit:
        lines.append(f"\n[Preview limited to {limit:,} of {len(data):,} bytes]")
    return "\n".join(lines) if lines else "(Empty file)"


def inspect_file(path: str | Path, preview_bytes: int = 256) -> dict:
    """Read a file and return metadata, signature, preview, strings and hash."""
    file_path = Path(path)
    data = file_path.read_bytes()
    preview = data[:preview_bytes]
    return {
        "name": file_path.name,
        "path": str(file_path.resolve()),
        "size": len(data),
        "header_hex": preview.hex(" ").upper(),
        "header_text": "".join(chr(b) if 32 <= b < 127 else "." for b in preview),
        "sha256": hashlib.sha256(data).hexdigest(),
        "signature": identify_signature(data),
        "strings": extract_strings(data),
        "hex_dump": make_hex_dump(data),
        "strings_truncated": len(extract_strings(data)) >= 2000,
    }


def compare_files(first_path: str | Path, second_path: str | Path) -> dict:
    """Compare two files by size, SHA-256, and first differing byte offsets."""
    first = Path(first_path).read_bytes()
    second = Path(second_path).read_bytes()
    first_differences = []
    for offset, (a, b) in enumerate(zip(first, second)):
        if a != b:
            first_differences.append(offset)
            if len(first_differences) >= 100:
                break
    return {
        "first_size": len(first),
        "second_size": len(second),
        "first_sha256": hashlib.sha256(first).hexdigest(),
        "second_sha256": hashlib.sha256(second).hexdigest(),
        "identical": first == second,
        "first_differing_offsets": first_differences,
        "more_differences_may_exist": len(first_differences) == 100,
    }
