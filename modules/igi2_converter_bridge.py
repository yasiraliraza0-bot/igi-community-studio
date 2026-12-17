"""Safe subprocess bridge for the community IGI 2 asset converter.

Only documented model-export operations are exposed. Original game assets are
always inputs; converted files are written to a separate export directory.
"""
import os
import shutil
import subprocess
from pathlib import Path


def find_igi2conv(game_root=None, configured_path=None):
    candidates = []
    if configured_path:
        candidates.append(Path(configured_path).expanduser())
    if game_root:
        root = Path(game_root)
        candidates.extend([
            root / "igi2conv.exe",
            root / "tools" / "igi2conv.exe",
            root / "tools" / "igi2conv" / "igi2conv.exe",
            root.parent / "igi2conv.exe",
        ])
    on_path = shutil.which("igi2conv.exe") or shutil.which("igi2conv")
    if on_path:
        candidates.append(Path(on_path))
    for candidate in candidates:
        try:
            if candidate.is_file() and candidate.suffix.casefold() in {".exe", ""}:
                return candidate.resolve()
        except OSError:
            continue
    return None


def is_environment_model(path):
    """Allow only clearly labelled environment/terrain model locations."""
    path = Path(path)
    labels = {"terrain", "environment", "building", "buildings", "architecture",
              "vegetation", "foliage", "tree", "trees", "rock", "rocks",
              "landscape", "world"}
    parts = [part.casefold() for part in path.parts[:-1]]
    stem = path.stem.casefold()
    return any(label in part for part in parts for label in labels) or any(
        label in stem for label in labels
    )


def build_mef_export_command(executable, source, destination):
    source = Path(source).resolve()
    destination = Path(destination).resolve()
    if source.suffix.casefold() not in {".mef", ".mex"}:
        raise ValueError("Only IGI 2 MEF/MEX model files can be exported.")
    if not is_environment_model(source):
        raise ValueError("Only clearly labelled environment and terrain models are supported.")
    if source == destination:
        raise ValueError("Export destination must not overwrite the source asset.")
    return [str(Path(executable).resolve()), "mef", "export", str(source), "-o", str(destination)]


def export_mef(executable, source, destination, timeout=180):
    executable = Path(executable)
    if not executable.is_file():
        raise FileNotFoundError(f"IGI2 converter executable was not found: {executable}")
    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError(f"Model file was not found: {source}")
    destination = Path(destination)
    command = build_mef_export_command(executable, source, destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        command,
        cwd=str(source.parent),
        capture_output=True,
        text=True,
        errors="replace",
        timeout=timeout,
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0,
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "Converter returned a non-zero exit code.").strip()
        raise RuntimeError(detail[-6000:])
    if not destination.is_file():
        raise RuntimeError("Converter reported success but did not create the expected OBJ file.")
    return {
        "output": destination.resolve(),
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "returncode": result.returncode,
        "size": destination.stat().st_size,
    }
