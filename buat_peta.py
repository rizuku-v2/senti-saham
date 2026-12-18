"""One-off: mosaic OSM tiles around IDX Jakarta, dark-tint, marker, save PNG.

Run once with: python buat_peta.py
Output: gambar/peta_idx.png (committed; the app only reads the PNG).
Tiles: (c) OpenStreetMap contributors, ODbL. Polite one-time fetch with UA + delay.
"""

import math
import time
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
LAT, LON = -6.2270, 106.8090  # IDX, SCBD Jakarta
Z, COLS, ROWS = 14, 4, 3
UA = {"User-Agent": "senti-saham/1.1 (https://github.com/rizuku-v2/senti-saham)"}


def deg2num(lat, lon, z):
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    yt = (1.0 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2.0 * n
    return xt, yt


cx, cy = deg2num(LAT, LON, Z)
x0, y0 = int(cx) - COLS // 2, int(cy) - ROWS // 2
mosaic = Image.new("RGB", (COLS * 256, ROWS * 256))
for dx in range(COLS):
    for dy in range(ROWS):
        url = f"https://tile.openstreetmap.org/{Z}/{x0 + dx}/{y0 + dy}.png"
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            tile = Image.open(r).convert("RGB")
        mosaic.paste(tile, (dx * 256, dy * 256))
        time.sleep(0.5)

# Dark tint to match the app theme, keep streets readable.
tint = Image.new("RGB", mosaic.size, (15, 23, 42))
mosaic = Image.blend(mosaic, tint, 0.35)

# Marker at IDX.
px = int((cx - x0) * 256)
py = int((cy - y0) * 256)
d = ImageDraw.Draw(mosaic)
for rad, col in ((16, (248, 113, 113, 90)), (9, (248, 113, 113)), (4, (255, 255, 255))):
    d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col[:3])
try:
    font = ImageFont.load_default(size=40)
except TypeError:
    font = ImageFont.load_default()
d.text((px + 22, py - 44), "IDX", fill=(241, 245, 249), font=font,
       stroke_width=2, stroke_fill=(15, 23, 42))

out = BASE / "gambar" / "peta_idx.png"
mosaic.save(out)
print("saved", out, mosaic.size)
