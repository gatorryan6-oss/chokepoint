"""M45: the plate's paper grain — a 160x160 tile of ink-coloured pixels
at whisper alpha, tiled under everything by CSS. Generated HERE, seeded,
so the shipping raster's provenance is this script (the finish review's
material fix #3: 'aged plate paper' must be a material, not a flat hex).
Offline rule: a repo-local PNG referenced relatively — no URL anywhere.

Run:  python tools/make_grain.py   ->  static/grain.png
"""
import struct
import zlib
from pathlib import Path

import numpy as np

SIZE = 160
SEED = 1861                      # Minard's carte figurative year
INK = (34, 28, 18)               # --ink
rng = np.random.default_rng(SEED)

# sparse speckle: most pixels fully transparent, a scattering of faint
# ink flecks, a very few darker ones (the plate's tooth)
alpha = np.zeros((SIZE, SIZE), dtype=np.uint8)
fleck = rng.random((SIZE, SIZE))
alpha[fleck > 0.62] = rng.integers(3, 9, (fleck > 0.62).sum())
alpha[fleck > 0.985] = rng.integers(10, 18, (fleck > 0.985).sum())

rgba = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)
rgba[..., 0], rgba[..., 1], rgba[..., 2] = INK
rgba[..., 3] = alpha

raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(SIZE))


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data)))


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))

out = Path(__file__).resolve().parent.parent / "static" / "grain.png"
out.write_bytes(png)
print(f"wrote {out} ({len(png)} bytes, seed {SEED})")
