#!/usr/bin/env python3
"""
Phase 1: Universal Substrate Texture Vault Generator.
Bakes seamless, tileable 1024x1024 tangent-space normal & roughness maps
for core packaging substrates into `public/textures/substrates/`:
  - kraft_corrugated_normal.png : E-flute / B-flute micro-corrugation + fiber grain
  - kraft_roughness.png         : Matte fiber dispersion roughness map
  - coated_paper_normal.png     : Subtle smooth coated paper grain (CCNB)
"""

from pathlib import Path
import numpy as np
from PIL import Image

SIZE = 1024
OUT_DIR = Path(__file__).resolve().parent.parent / "public" / "textures" / "substrates"


def tileable_value_noise(size: int, grid: int, seed: int) -> np.ndarray:
    """Generate seamless periodic value noise using bilinear interpolation with smoothstep."""
    rng = np.random.default_rng(seed)
    base = rng.random((grid, grid), dtype=np.float32)

    coords = np.linspace(0, grid, size, endpoint=False, dtype=np.float32)
    i0 = np.floor(coords).astype(np.int32) % grid
    i1 = (i0 + 1) % grid
    f = coords - np.floor(coords)
    # Quintic smoothstep for C2 continuity across tile boundaries
    u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0)

    u_col = u[:, None]
    u_row = u[None, :]

    v00 = base[np.ix_(i0, i0)]
    v10 = base[np.ix_(i1, i0)]
    v01 = base[np.ix_(i0, i1)]
    v11 = base[np.ix_(i1, i1)]

    top = v00 * (1.0 - u_row) + v01 * u_row
    bot = v10 * (1.0 - u_row) + v11 * u_row
    return top * (1.0 - u_col) + bot * u_col


def tileable_fbm(size: int, octaves: list[tuple[int, float]], seed: int) -> np.ndarray:
    """Multi-octave seamless fractional Brownian motion normalized to [0, 1]."""
    acc = np.zeros((size, size), dtype=np.float32)
    weight_sum = 0.0
    for idx, (grid, weight) in enumerate(octaves):
        acc += tileable_value_noise(size, grid, seed + idx * 97) * weight
        weight_sum += weight
    return acc / max(weight_sum, 1e-6)


def height_to_normal_map(height: np.ndarray, strength: float) -> Image.Image:
    """Convert a periodic 2D heightfield into a tangent-space RGB normal map."""
    # Periodic central differences via np.roll guarantee seamless edges
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * 0.5 * strength

    nx = -dx
    ny = -dy
    nz = np.ones_like(height, dtype=np.float32)

    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len

    rgb = np.stack(
        [
            np.clip((nx * 0.5 + 0.5) * 255.0, 0, 255),
            np.clip((ny * 0.5 + 0.5) * 255.0, 0, 255),
            np.clip((nz * 0.5 + 0.5) * 255.0, 0, 255),
        ],
        axis=-1,
    ).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def generate_kraft_corrugated_normal() -> Path:
    """E-flute / B-flute micro-corrugation ribs combined with coarse kraft paper fibers."""
    y = np.linspace(0, 2.0 * np.pi, SIZE, endpoint=False, dtype=np.float32)
    # 64 flutes per tile (exact integer frequency => seamless vertical tiling)
    flute_wave = 0.5 + 0.5 * np.sin(y * 64.0)
    # Slight harmonic flattening to mimic linerboard bridging over flute crests
    flute_profile = np.power(flute_wave, 0.75)[:, None]
    flute_grid = np.broadcast_to(flute_profile, (SIZE, SIZE)).astype(np.float32)

    fiber_grain = tileable_fbm(
        SIZE,
        octaves=[(16, 0.15), (64, 0.30), (128, 0.35), (256, 0.20)],
        seed=4001,
    )
    # Directional fiber streaks along machine direction (horizontal)
    streak_noise = tileable_value_noise(SIZE, 32, seed=4099)
    height = flute_grid * 0.65 + fiber_grain * 0.28 + streak_noise * 0.07

    img = height_to_normal_map(height, strength=3.2)
    out_path = OUT_DIR / "kraft_corrugated_normal.png"
    img.save(out_path, format="PNG", optimize=True)
    return out_path


def generate_kraft_roughness() -> Path:
    """Matte fiber dispersion roughness map (values calibrated around 0.78 - 0.96)."""
    coarse = tileable_fbm(
        SIZE,
        octaves=[(16, 0.25), (64, 0.35), (128, 0.25), (256, 0.15)],
        seed=5003,
    )
    speckle = tileable_value_noise(SIZE, 256, seed=5077)
    rough = 0.78 + (coarse * 0.14 + speckle * 0.04)
    gray = np.clip(rough * 255.0, 0, 255).astype(np.uint8)

    img = Image.fromarray(gray, mode="L")
    out_path = OUT_DIR / "kraft_roughness.png"
    img.save(out_path, format="PNG", optimize=True)
    return out_path


def generate_coated_paper_normal() -> Path:
    """Subtle, smooth coated paper grain for 350GSM CCNB."""
    micro_grain = tileable_fbm(
        SIZE,
        octaves=[(32, 0.20), (128, 0.35), (256, 0.45)],
        seed=6119,
    )
    img = height_to_normal_map(micro_grain, strength=0.95)
    out_path = OUT_DIR / "coated_paper_normal.png"
    img.save(out_path, format="PNG", optimize=True)
    return out_path


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generated = [
        generate_kraft_corrugated_normal(),
        generate_kraft_roughness(),
        generate_coated_paper_normal(),
    ]
    for path in generated:
        size_kb = path.stat().st_size / 1024.0
        print(f"Generated {path.relative_to(OUT_DIR.parent.parent.parent)} ({SIZE}x{SIZE}, {size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
