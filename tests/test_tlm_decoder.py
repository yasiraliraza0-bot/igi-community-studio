import struct

import pytest

from modules.terrain_inspector import decode_tlm


def make_tlm(path, width=2, height=1, pixels=b"\x10\x20\x30\xFF\x40\x50\x60\xFF"):
    header = (
        b"ILSF"
        + struct.pack("<I", 1008981770)
        + struct.pack("<7I", 2026, 12, 18, 1, 2, 3, 4)
        + struct.pack("<I", 3)
        + struct.pack("<II", width, height)
    )
    path.write_bytes(header + pixels)
    return path


def test_decode_tlm_reads_dimensions_and_bgra_pixels(tmp_path):
    path = make_tlm(tmp_path / "sample.tlm")
    result = decode_tlm(path)
    assert (result["width"], result["height"]) == (2, 1)
    assert result["pixel_format"] == "BGRA8888"
    assert result["pixel_offset"] == 48
    assert result["pixels"] == b"\x10\x20\x30\xFF\x40\x50\x60\xFF"


def test_decode_tlm_rejects_bad_signature(tmp_path):
    path = make_tlm(tmp_path / "bad.tlm")
    path.write_bytes(b"NOPE" + path.read_bytes()[4:])
    with pytest.raises(ValueError, match="signature"):
        decode_tlm(path)


def test_decode_tlm_rejects_payload_length_mismatch(tmp_path):
    path = make_tlm(tmp_path / "short.tlm")
    path.write_bytes(path.read_bytes()[:-4])
    with pytest.raises(ValueError, match="size mismatch"):
        decode_tlm(path)


def test_decode_tlm_rejects_unreasonable_dimensions(tmp_path):
    path = tmp_path / "huge.tlm"
    header = (
        b"ILSF" + struct.pack("<I", 1) + struct.pack("<7I", *([0] * 7))
        + struct.pack("<I", 3) + struct.pack("<II", 9000, 1)
    )
    path.write_bytes(header)
    with pytest.raises(ValueError, match="dimensions"):
        decode_tlm(path)


def test_decode_tlm_rejects_non_tlm_extension(tmp_path):
    path = make_tlm(tmp_path / "sample.bin")
    with pytest.raises(ValueError, match="only"):
        decode_tlm(path)
