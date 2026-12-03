"""Graphics and frame-pacing presets for PPSSPP ppsspp.ini."""

from __future__ import annotations

BACKENDS = {
    "opengl": 0,
    "direct3d11": 2,
    "vulkan": 3,
}

PRESETS: dict[str, dict[str, str]] = {
    "uhd-60": {
        "InternalResolution": "8",       # 8x PSP (~4K UHD)
        "AnisotropyLevel": "4",          # 16x Anisotropic Filtering
        "TexScalingLevel": "3",          # 3x xBRZ texture upscaling
        "TexScalingType": "0",           # xBRZ
        "TextureFiltering": "1",         # Auto
        "SplineBezierQuality": "2",      # High
        "HardwareTransform": "True",
        "SoftwareSkinning": "True",
        "VertexCache": "True",
        "FrameSkip": "0",
        "VSyncInterval": "True",
        "ForceMaxEmulatedFPS": "60",
    },
    "uhd-120": {
        "InternalResolution": "8",       # 8x PSP (~4K UHD)
        "AnisotropyLevel": "4",          # 16x Anisotropic Filtering
        "TexScalingLevel": "3",          # 3x xBRZ texture upscaling
        "TexScalingType": "0",           # xBRZ
        "TextureFiltering": "1",         # Auto
        "SplineBezierQuality": "2",      # High
        "HardwareTransform": "True",
        "SoftwareSkinning": "True",
        "VertexCache": "True",
        "FrameSkip": "0",
        "VSyncInterval": "False",
        "ForceMaxEmulatedFPS": "120",
    },
    "balanced": {
        "InternalResolution": "3",       # 3x PSP (~1080p)
        "AnisotropyLevel": "3",          # 8x Anisotropic Filtering
        "TexScalingLevel": "2",          # 2x xBRZ
        "TexScalingType": "0",
        "TextureFiltering": "1",
        "SplineBezierQuality": "1",
        "HardwareTransform": "True",
        "SoftwareSkinning": "True",
        "VertexCache": "True",
        "FrameSkip": "0",
        "VSyncInterval": "True",
        "ForceMaxEmulatedFPS": "60",
    },
}


def build_graphics_settings(preset_name: str, backend: str = "vulkan") -> dict[str, str]:
    """Return merged [Graphics] key-value pairs for the chosen preset and backend."""
    key = preset_name.strip().lower()
    if key not in PRESETS:
        raise ValueError(f"Unknown preset '{preset_name}'. Choose from: {', '.join(PRESETS)}")

    backend_key = backend.strip().lower()
    if backend_key not in BACKENDS:
        raise ValueError(f"Unknown backend '{backend}'. Choose from: {', '.join(BACKENDS)}")

    settings = dict(PRESETS[key])
    settings["GraphicsBackend"] = str(BACKENDS[backend_key])
    return settings
