"""CLI entry point for ppsspp-uhd-launcher."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from src.ini_tuner import apply_preset_to_ini, find_ppsspp_executable
from src.iso_scanner import launch_game, scan_isos
from src.presets import BACKENDS, PRESETS


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PPSSPP UHD 4K Auto-Tuner & 60/120 FPS ISO Launcher.")
    parser.add_argument("--scan", type=Path, help="Folder containing .iso / .cso PSP games.")
    parser.add_argument("--apply-preset", choices=list(PRESETS.keys()), help="Apply graphics preset to ppsspp.ini.")
    parser.add_argument("--backend", choices=list(BACKENDS.keys()), default="vulkan", help="Graphics backend.")
    parser.add_argument("--ini", default=None, help="Optional custom ppsspp.ini path.")
    parser.add_argument("--launch", type=Path, help="Launch an .iso or .cso file in PPSSPP.")
    parser.add_argument("--install-ppsspp", action="store_true", help="Install PPSSPP via Windows winget.")
    args = parser.parse_args(argv)

    if args.install_ppsspp:
        subprocess.run(["winget", "install", "--id", "PPSSPPTeam.PPSSPP", "--accept-package-agreements"], check=True)
        return 0

    exe = find_ppsspp_executable()

    if args.apply_preset:
        ini_path, backup = apply_preset_to_ini(
            preset_name=args.apply_preset,
            backend=args.backend,
            ini_override=args.ini,
            exe_path=exe,
        )
        print(f"Applied preset '{args.apply_preset}' ({args.backend}) -> {ini_path}")
        if backup:
            print(f"Backup saved: {backup}")

    if args.scan:
        games = scan_isos(args.scan)
        print(f"Found {len(games)} PSP image(s) in {args.scan}:")
        for g in games:
            print(f"- {g.title} ({g.size_mb} MB) -> {g.path}")

    if args.launch:
        if not exe:
            print("Error: PPSSPP executable not found. Run with --install-ppsspp or install PPSSPP first.")
            return 1
        launch_game(exe, args.launch)
        print(f"Launched {args.launch.name} with {exe.name}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
