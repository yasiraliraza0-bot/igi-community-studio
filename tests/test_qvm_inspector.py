import hashlib
from pathlib import Path
from modules.qvm_inspector import extract_strings, inspect_file


def test_inspect_file_returns_metadata(tmp_path: Path):
    sample = tmp_path / "sample.qvm"
    payload = b"LOOP\x00\x01Example"
    sample.write_bytes(payload)

    result = inspect_file(sample)

    assert result["name"] == "sample.qvm"
    assert result["size"] == len(payload)
    assert result["sha256"] == hashlib.sha256(payload).hexdigest()
    assert result["header_hex"].startswith("4C 4F 4F 50")
    assert result["strings"][0]["text"] == "LOOP"
    assert result["strings"][0]["offset"] == 0


def test_preview_respects_byte_limit(tmp_path: Path):
    sample = tmp_path / "large.bin"
    sample.write_bytes(bytes(range(32)))

    result = inspect_file(sample, preview_bytes=4)

    assert result["header_hex"] == "00 01 02 03"
    assert result["header_text"] == "...."


def test_extract_strings_reports_offsets_and_skips_short_runs():
    data = b"ab\x00HELLO\x00world!"
    result = extract_strings(data, min_length=4)

    assert result == [
        {"offset": 3, "text": "HELLO"},
        {"offset": 9, "text": "world!"},
    ]
