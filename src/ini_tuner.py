"""Locate PPSSPP on Windows and safely apply UHD graphics presets to ppsspp.ini."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from src.presets import build_graphics_settings


def find_ppsspp_executable(override: str | None = None) -> Path | None:
    """Locate PPSSPPWindows64.exe or PPSSPPWindows.exe on Windows."""
    if override:
        p = Path(override)
        return p if p.exists() else None

    env_override = os.environ.get("PPSSPP_EXE", "").strip()
    if env_override and Path(env_override).exists():
        return Path(env_override)

    for exe_name in ("PPSSPPWindows64.exe", "PPSSPPWindows.exe"):
        found = shutil.which(exe_name)
        if found:
            return Path(found)

    candidates = [
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "PPSSPP" / "PPSSPPWindows64.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "PPSSPP" / "PPSSPPWindows64.exe",
        Path.home() / "scoop" / "apps" / "ppsspp" / "current" / "PPSSPPWindows64.exe",
    ]
    return next((c for c in candidates if c.exists()), None)


def find_ppsspp_ini(override: str | None = None, exe_path: Path | None = None) -> Path:
    """Resolve ppsspp.ini path (creates parent dir if needed when writing)."""
    if override:
        return Path(override)

    env_override = os.environ.get("PPSSPP_INI", "").strip()
    if env_override:
        return Path(env_override)

    if exe_path:
        portable = exe_path.parent / "memstick" / "PSP" / "SYSTEM" / "ppsspp.ini"
        if portable.exists():
            return portable

    docs_ini = Path.home() / "Documents" / "PPSSPP" / "PSP" / "SYSTEM" / "ppsspp.ini"
    return docs_ini


def apply_ini_settings(ini_path: Path, updates: dict[str, str], section: str = "Graphics") -> Path | None:
    """Surgically update `[Graphics]` keys in ppsspp.ini while preserving all other settings."""
    ini_path.parent.mkdir(parents=True, exist_ok=True)
    backup_path: Path | None = None

    if ini_path.exists():
        backup_path = ini_path.with_suffix(".ini.bak")
        shutil.copy2(ini_path, backup_path)
        lines = ini_path.read_text(encoding="utf-8", errors="replace").splitlines()
    else:
        lines = [f"[{section}]"]

    out: list[str] = []
    in_section = False
    found_section = False
    remaining = dict(updates)

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if in_section and remaining:
                for k, v in remaining.items():
                    out.append(f"{k} = {v}")
                remaining.clear()
            sec_name = stripped[1:-1].strip()
            in_section = sec_name.lower() == section.lower()
            if in_section:
                found_section = True
            out.append(line)
            continue

        if in_section and "=" in line and not stripped.startswith((";", "#")):
            key_part = line.split("=", 1)[0].strip()
            if key_part in remaining:
                out.append(f"{key_part} = {remaining.pop(key_part)}")
                continue

        out.append(line)

    if not found_section:
        out.append(f"[{section}]")
    for k, v in remaining.items():
        out.append(f"{k} = {v}")

    ini_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return backup_path


def apply_preset_to_ini(
    preset_name: str,
    backend: str = "vulkan",
    ini_override: str | None = None,
    exe_path: Path | None = None,
) -> tuple[Path, Path | None]:
    """Apply a named UHD/FPS preset to ppsspp.ini and return (ini_path, backup_path)."""
    ini_path = find_ppsspp_ini(override=ini_override, exe_path=exe_path)
    settings = build_graphics_settings(preset_name=preset_name, backend=backend)
    backup = apply_ini_settings(ini_path, settings, section="Graphics")
    return ini_path, backup
