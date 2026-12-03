# ppsspp-uhd-launcher

Windows Desktop GUI & CLI auto-tuner and `.iso` / `.cso` game launcher for **PPSSPP** ([hrydgard/ppsspp](https://github.com/hrydgard/ppsspp)), pre-configured with **UHD 4K (8x PSP)** internal resolution, **xBRZ texture upscaling**, **16x anisotropic filtering**, and **60 / 120 FPS** presets.

---

## Features
- **One-Click PPSSPP Installer**: Detects `PPSSPPWindows64.exe` or installs official PPSSPP via Windows `winget`.
- **UHD & High-FPS Presets**:
  - `uhd-60` — `8x PSP` (~4K UHD), `3x xBRZ` texture scaling, `16x` anisotropic filtering, VSync `60 FPS`.
  - `uhd-120` — `8x PSP` (~4K UHD), `3x xBRZ`, VSync off, `120 FPS` target.
  - `balanced` — `3x PSP` (~1080p), `2x xBRZ`, `60 FPS` for battery/lightweight mode.
- **Safe `ppsspp.ini` Patching**: Creates `ppsspp.ini.bak` before updating `[Graphics]` and preserves all your existing controls, cheats, and general settings.
- **Zero External Dependencies**: Pure Python 3.10+ (`tkinter` GUI + CLI + `unittest`).

---

## Quick Start (Windows)

```bash
git clone https://github.com/Im044/ppsspp-uhd-launcher.git
cd ppsspp-uhd-launcher
```

### 1. Launch Desktop GUI
Double-click `Launch-PPSSPP-UHD.bat` or run:
```bash
python -m src.gui
```

### 2. CLI Usage
```bash
# Install PPSSPP via winget (if not installed)
python -m src.cli --install-ppsspp

# Apply UHD 4K 120 FPS Vulkan preset
python -m src.cli --apply-preset uhd-120 --backend vulkan

# Scan your PSP ISO/CSO folder
python -m src.cli --scan "D:\PSP_Games"

# Apply UHD 60 FPS and launch a game
python -m src.cli --apply-preset uhd-60 --launch "D:\PSP_Games\Tekken6.iso"
```

### 3. Run Tests
```bash
python -m unittest discover -s tests -v
```

---

## Attribution & License
- Designed for use with the open-source **PPSSPP** emulator ([hrydgard/ppsspp](https://github.com/hrydgard/ppsspp)). Bring your own legally dumped `.iso` / `.cso` game backups.
- MIT License — see [LICENSE](./LICENSE).
