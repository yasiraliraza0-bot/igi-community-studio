"""Read-only inventory of locally installed IGI 2 mission folders.

This module intentionally catalogs mission files without decoding or changing
proprietary level data.
"""
from pathlib import Path

DEFAULT_GAME_ROOT = Path(r"C:\\MagiPacks\\Project IGI 2 - Covert Strike")
MISSION_FILENAMES = {"mission.qsc", "objects.qsc", "objects.qvm", "mission.qvm"}


def discover_missions(root):
    root = Path(root).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))

    missions_root = root if root.name.casefold() == "missions" else root / "missions"
    if not missions_root.is_dir():
        nested = root / "pc" / "missions"
        if nested.is_dir():
            missions_root = nested
        else:
            raise FileNotFoundError(
                "Could not find a missions folder. Select the game PC folder or its missions folder."
            )

    results = []
    for directory in sorted([missions_root] + [p for p in missions_root.rglob("*") if p.is_dir()], key=lambda p: str(p).casefold()):
        try:
            files = [p for p in directory.iterdir() if p.is_file() and p.name.casefold() in MISSION_FILENAMES]
        except OSError:
            continue
        if not files:
            continue
        rel = directory.relative_to(missions_root)
        results.append({
            "name": directory.name,
            "group": str(rel.parent) if str(rel.parent) != "." else "missions",
            "path": str(directory),
            "files": sorted(p.name for p in files),
            "has_source": any(p.name.casefold() == "objects.qsc" for p in files),
            "has_compiled": any(p.name.casefold() == "objects.qvm" for p in files),
        })
    return results
