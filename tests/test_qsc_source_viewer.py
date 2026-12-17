from pathlib import Path

import pytest

from ui.qsc_source_viewer_dialog import MAX_SOURCE_BYTES, read_qsc_source


def test_reads_utf8_qsc_and_hashes_original_bytes(tmp_path):
    path = tmp_path / "objects.qsc"
    raw = b'Level_New("demo");\n'
    path.write_bytes(raw)

    result = read_qsc_source(path)

    assert result["content"] == 'Level_New("demo");\n'
    assert result["encoding"] == "UTF-8"
    assert result["size"] == len(raw)
    assert len(result["sha256"]) == 64


def test_reads_windows_1252_qsc(tmp_path):
    path = tmp_path / "mission.qsc"
    path.write_bytes('Name("café");'.encode("cp1252"))

    result = read_qsc_source(path)

    assert result["encoding"] == "Windows-1252"
    assert "café" in result["content"]


def test_rejects_source_larger_than_viewer_limit(tmp_path):
    path = tmp_path / "large.qsc"
    path.write_bytes(b"x" * (MAX_SOURCE_BYTES + 1))

    with pytest.raises(ValueError, match="viewer limit"):
        read_qsc_source(path)
