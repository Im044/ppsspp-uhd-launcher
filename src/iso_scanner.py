"""Scan PSP .iso/.cso game libraries and launch games via PPSSPP."""

from __future__ import annotations

import subprocess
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


def launch_game(ppsspp_exe: Path, iso_path: Path, fullscreen: bool = True) -> subprocess.Popen[bytes]:
    """Launch a PSP ISO/CSO with PPSSPP."""
    cmd = [str(ppsspp_exe)]
    if fullscreen:
        cmd.append("--fullscreen")
    cmd.append(str(iso_path))
    return subprocess.Popen(cmd)
