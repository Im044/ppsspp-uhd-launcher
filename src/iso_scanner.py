"""Scan PSP .iso/.cso game libraries and launch games via PPSSPP."""

from __future__ import annotations

import subprocess
import zipfile
from dataclasses import dataclass
from pathlib import Path

GAME_EXTENSIONS = {".iso", ".cso"}


@dataclass(frozen=True)
class PspGame:
    title: str
    path: Path
    size_mb: float


def scan_isos(folder: Path) -> list[PspGame]:
    """Recursively discover .iso and .cso PSP images in `folder`."""
    if not folder.exists() or not folder.is_dir():
        return []
    games: list[PspGame] = []
    for item in sorted(folder.rglob("*")):
        if item.is_file() and item.suffix.lower() in GAME_EXTENSIONS:
            size_mb = round(item.stat().st_size / (1024 * 1024), 1)
            games.append(PspGame(title=item.stem, path=item, size_mb=size_mb))
    return games


def extract_zip_isos(zip_path: Path, dest_dir: Path | None = None) -> list[Path]:
    """Safely extract .iso/.cso files from a downloaded .zip archive."""
    target_root = (dest_dir or zip_path.parent).resolve()
    extracted: list[Path] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            if member.is_dir():
                continue
            member_name = Path(member.filename).name
            if Path(member_name).suffix.lower() not in GAME_EXTENSIONS:
                continue
            out_path = (target_root / member_name).resolve()
            if out_path.parent != target_root:
                continue
            with zf.open(member, "r") as src, open(out_path, "wb") as dst:
                dst.write(src.read())
            extracted.append(out_path)
    return extracted


def launch_game(ppsspp_exe: Path, iso_path: Path, fullscreen: bool = True) -> subprocess.Popen[bytes]:
    """Launch a PSP ISO/CSO with PPSSPP."""
    cmd = [str(ppsspp_exe)]
    if fullscreen:
        cmd.append("--fullscreen")
    cmd.append(str(iso_path))
    return subprocess.Popen(cmd)
