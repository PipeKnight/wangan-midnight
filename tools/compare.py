"""compare.py pictures RUN_A RUN_B   per-frame difference of two runs with the same capture frames, and worst.png
compare.py sound RUN [RUN_B]      level per 5 s, silence, clipping, clicks; whether both runs made the same samples
"""
from pathlib import Path
import sys

import numpy as np

RUNS = Path(__file__).resolve().parents[1] / "local/runs"


def pictures(a, b):
    from PIL import Image
    rows = []
    for one in sorted((RUNS / a).glob("frame_*.ppm")):
        two = RUNS / b / one.name
        if not two.exists():
            continue
        x, y = (np.asarray(Image.open(p).convert("RGB"), dtype=int) for p in (one, two))
        if x.shape != y.shape:
            print(one.name, "sizes differ", x.shape, y.shape)
            continue
        d = np.abs(x - y).max(axis=2)
        rows.append(((d > 8).mean() * 100, d.mean(), d.max(), one.name, (d > 0).mean() * 100))
    print(f"{len(rows)} frames, {sum(r[2] == 0 for r in rows)} identical")
    for r in sorted(rows, reverse=True)[:6]:
        print(f"{r[3]}: {r[4]:.2f}% of pixels differ, {r[0]:.2f}% by more than 8, mean {r[1]:.3f}, largest {r[2]}")
    if rows:
        print(f"median share above 8: {np.median([r[0] for r in rows]):.3f}%")
        name = max(rows)[3]
        x, y = (Image.open(RUNS / run / name).convert("RGB") for run in (a, b))
        d = np.abs(np.asarray(x, dtype=int) - np.asarray(y, dtype=int)).clip(0, 63) * 4
        sheet = Image.new("RGB", (x.width * 3, x.height))
        for k, image in enumerate((x, y, Image.fromarray(d.astype("uint8")))):
            sheet.paste(image, (k * x.width, 0))
        sheet.save(RUNS / b / "worst.png")


def load(run):
    data = (RUNS / run / "chip.wav").read_bytes()
    at = data.index(b"data") + 8
    return int.from_bytes(data[24:28], "little"), np.frombuffer(data[at:at + (len(data) - at) // 4 * 4], "<i2").reshape(-1, 2)


def sound(a, b=None):
    rate, x = load(a)
    f = x.astype(float)
    print(f"{a}: {len(x) / rate:.1f} s at {rate} Hz, peak {np.abs(f).max():.0f}, full-scale samples {(np.abs(f) >= 32767).sum()}")
    step = rate * 5
    print("rms L/R per 5 s:", " ".join(f"{np.sqrt((f[i:i + step, 0] ** 2).mean()):.0f}/{np.sqrt((f[i:i + step, 1] ** 2).mean()):.0f}" for i in range(0, len(f) - step // 2, step)))
    quiet = np.abs(x).max(axis=1) == 0
    edges = np.flatnonzero(np.diff(np.concatenate([[0], quiet.view("i1"), [0]])))
    gaps = [(s / rate, (e - s) / rate) for s, e in zip(edges[::2], edges[1::2]) if e - s > rate * 0.05]
    print("digital silence over 50 ms:", [(round(s, 2), round(n, 2)) for s, n in gaps][:12])
    jumps = np.abs(np.diff(f, axis=0)).max(axis=1)
    print("largest sample step", jumps.max(), "steps above 20000:", int((jumps > 20000).sum()))
    if b:
        y = load(b)[1]
        n = min(len(x), len(y))
        print("samples identical to", b, bool((x[:n] == y[:n]).all()), "lengths", len(x), len(y))


if __name__ == "__main__":
    {"pictures": pictures, "sound": sound}[sys.argv[1]](*sys.argv[2:])
