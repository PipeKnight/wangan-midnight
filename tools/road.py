"""Build the line and usable width for tools/pilot.py race from logged runs.

road.py OUT RUN[:FIRST:LAST][,RUN...] RUN...   writes "x z low high speed" per point: the rival's path, the lateral range
(metres, positive left) that any vehicle has used there and the rival's best speed (m/s) at that point in any run. RUN@2 takes the rival from car slot 2 instead of 1. Positions come only from cars.txt files of earlier runs.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pilot import Line

RUNS = Path(__file__).resolve().parents[1] / "local/runs"


def rows(run):
    """Rows of a run with the rival's car always in slot 1."""
    run, _, slot = run.partition("@")
    slot = int(slot or 1)  # swapping slot 1 with itself changes nothing
    table = [list(map(float, row.split())) for row in (RUNS / run / "cars.txt").read_text().splitlines()]
    for r in table:
        r[4:7], r[1 + 3 * slot:4 + 3 * slot] = r[1 + 3 * slot:4 + 3 * slot], r[4:7]
    return table


def main():
    out, spec, *runs = sys.argv[1:]
    path = []
    for part in spec.split(","):
        run, *limits = part.split(":")
        first, last = map(int, limits) if limits else (0, 1 << 30)
        part = [(r[4], r[6]) for r in rows(run) if first <= r[0] <= last]
        if path:  # join at the point closest to the end so far
            part = part[min(range(len(part)), key=lambda k: math.dist(part[k], path[-1])) + 1:]
        path += part
    Path(out).write_text("".join(f"{x} {z}\n" for x, z in path))
    line = Line(out)
    n = len(line.points)
    used = [[] for _ in range(n)]
    best = [0.0] * n
    for run in runs:
        table = rows(run)
        for a, b in zip(table[::6], table[12::6]):
            v = math.dist((a[4], a[6]), (b[4], b[6])) * 60 / (b[0] - a[0])
            spot = (a[4] + b[4]) / 2, (a[6] + b[6]) / 2
            near = min(range(n), key=lambda k: (line.points[k][0] - spot[0]) ** 2 + (line.points[k][1] - spot[1]) ** 2)
            if v < 110 and math.dist(line.points[near], spot) < 9:
                for k in range(max(0, near - 3), min(n, near + 4)):
                    best[k] = max(best[k], v)
        for r in table[::6]:
            for i in range((len(r) - 1) // 3):
                spot = r[1 + 3 * i], r[3 + 3 * i]
                near = min(range(n), key=lambda k: (line.points[k][0] - spot[0]) ** 2 + (line.points[k][1] - spot[1]) ** 2)
                if 0 < near < n - 1 and abs(side := line.side(near, spot)) < 10:
                    used[near].append(side)
    with open(out, "w") as f:
        for k, (x, z) in enumerate(line.points):
            around = [s for group in used[max(0, k - 25):k + 26] for s in group] or [0.0]
            low, high = min(around) + 0.8, max(around) - 0.8
            if high - low < 3:  # only the rival has been here: assume a second lane on the usual side
                low, high = min(low, -3.4), max(high, 0.4)
            f.write(f"{x:.2f} {z:.2f} {low:.2f} {high:.2f} {best[k]:.1f}\n")


if __name__ == "__main__":
    main()
