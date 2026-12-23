#!/usr/bin/env python3
"""Print how full both battle gauges are in the captures of a run: gauge.py RUN..."""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def filled(picture, left, right):
    row = [picture.getpixel((x, picture.height * 24 // 336))[:3] for x in range(left, right)]
    return sum(max(p) > 110 and max(p) - min(p) > 60 for p in row) / len(row)


for run in sys.argv[1:]:
    print(run, "frame player% rival%")
    for path in sorted((ROOT / "local/runs" / run).glob("frame_*.ppm")):
        picture = Image.open(path).convert("RGB")
        w = picture.width
        print(int(path.stem[6:]), *(f"{filled(picture, a * w // 480, b * w // 480):4.0%}" for a, b in ((18, 204), (276, 462))))
