"""Time 20 seconds of two scenes on Vulkan, at 1x and 2x and on several numbers of cores.

Meaningful only while nothing else uses the machine. `start` is the introduction and start of the first battle, `busy` the first battle of
stage 4 at 300 km/h with two rivals and traffic. Both start from a saved state and take their pad input from tests/inputs/, so no driver
process takes part. Make the states once, see docs/ACCEPTANCE.md, `pre-battle` and `fourth-mid`.

Unmeasured runs come first, until one of them compiles nothing. The script fails if a measured run then adds a vector program or a
translated piece of processor code, interprets a vector program, builds a shader after the state is loaded, or ends at another guest
cycle than the others. The renderer builds all its shaders before that point, for every scale.
A run is repeated when the queue paused it: this process is paused along with the game, so a gap in its own clock ticks shows it.
A run that could not have its cores is marked WRONG CORES. A long frame without such a gap is the game's and stays in the figures. Drawing is uncapped and goes to SDL's dummy video driver,
so presenting to a real screen is left out. For a short quiet window run `--fill` before it and `--ready` in it: that leaves the
unmeasured runs out, reports a run that fails and goes on with the next. Method: tools/perf.py of the Bomberman Kart project (a322477).
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time

from run import BACKEND, BUILD, GAME, ROOT, pad_options

SCENES = {"start": ("pre-battle", 7500, "stage1-win.txt"), "busy": ("fourth-mid", 31500, "stage4-win.txt")}  # state, its frame, pad input
BUDGET = 1000 / 60   # ms per frame
LOADING = 5          # frames after loading the state that are left out
PAUSE = 0.5          # seconds without a tick of this process


class Ticks(threading.Thread):
    """Longest gap between two clock ticks of this process while a run is going on."""

    def __init__(self):
        super().__init__(daemon=True)
        self.gap, self.done = 0.0, threading.Event()

    def run(self):
        last = time.monotonic()
        while not self.done.wait(0.05):
            now = time.monotonic()
            self.gap, last = max(self.gap, now - last), now

    def stop(self):
        self.done.set()
        self.join()
        return self.gap


def late_shaders(text):
    """Log lines about shaders built after the state was loaded, so while the game ran."""
    return re.findall(r"^\[gpu\].*(?:compiled|prepared).*", text.partition("[state] loaded")[2], re.M)


def measure(rows):
    """rows: frame, wall ms, CPU ms, waits for window and sound, shapes, interpreted vector programs, queued sound."""
    wall = sorted(float(row[1]) for row in rows)
    cpu = sorted(float(row[2]) for row in rows)
    slowest, twentieth = wall[-max(1, len(wall) // 100):], wall[-max(1, len(wall) // 20):]
    return {"frames": len(wall), "average_fps": round(len(wall) * 1000 / sum(wall), 1),
            "median_fps": round(1000 / wall[len(wall) // 2], 1),
            "five_percent_low_fps": round(len(twentieth) * 1000 / sum(twentieth), 1),
            "one_percent_low_fps": round(len(slowest) * 1000 / sum(slowest), 1),
            "worst_ms": wall[-1], "worst_frame": int(max(rows, key=lambda row: float(row[1]))[0]),
            "median_ms": wall[len(wall) // 2], "p95_ms": wall[int(len(wall) * .95)],
            "frames_over_budget": sum(ms > BUDGET for ms in wall), "median_cpu_ms": cpu[len(cpu) // 2]}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scenes", nargs="+", choices=SCENES, default=["busy"])
    parser.add_argument("--fill", action="store_true", help="only the unmeasured runs, which compile everything")
    parser.add_argument("--ready", action="store_true", help="only the measured runs, after --fill")
    parser.add_argument("--software", action="store_true", help="draw on the processor, to try this script without a graphics card; the figures mean nothing")
    parser.add_argument("--out", type=Path, help="folder for results and compiled pieces instead of local/perf")
    parser.add_argument("--frames", type=int, default=1200)
    parser.add_argument("--cores", type=int, nargs="+", default=[0, 2], help="how many of the allowed cores; 0: all")
    parser.add_argument("--pool", type=int, nargs="+", help="the cores to choose from instead of the allowed ones")
    parser.add_argument("--scales", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--build", default=BUILD, help="another folder below local/backend/build, with its own results folder")
    args = parser.parse_args()
    own = "" if args.build == BUILD else f"-{args.build}"
    runner = (BACKEND / "build" / args.build / "ps2run").resolve(strict=True)
    disc = json.loads((ROOT / "local/disc.json").read_text())
    out, made = ((args.out / "runs").resolve(), (args.out / "compiled").resolve()) if args.out else (ROOT / f"local/perf{own}", ROOT / f"local/perf-compiled{own}")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for name in ("vu", "ee"):
        (made / name).mkdir(parents=True, exist_ok=True)
    allowed = args.pool or sorted(os.sched_getaffinity(0))
    results = {"build": args.build, "renderer": "software" if args.software else "Vulkan", "allowed_cores": allowed, "load_before": os.getloadavg()}
    print(f"build {args.build}, {results['renderer']}, cores {allowed} of {sorted(os.sched_getaffinity(0))}, load {results['load_before'][0]:.1f}", flush=True)

    def compiled():
        return {str(p.relative_to(made)) for p in made.rglob("*") if p.is_file() and "include" not in p.parts}

    def usable(cores):
        return set(cores) <= os.sched_getaffinity(0)  # a queue can move a running job to other cores

    def run(name, scene, scale, cores=None):
        state, first, inputs = SCENES[scene]
        state, end = ROOT / f"local/runs/{state}/route.state", first + args.frames
        pad = pad_options(ROOT / "tests/inputs" / inputs, first + 1, end)
        folder = out / name
        folder.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_GPU_BACKEND="vulkan", PS2_SCALE=str(scale), PS2_AUTO_SCALE="0", PS2_NO_LIMIT="1", PS2_NO_LOG_COPY="1",
                   PS2_VU_LIVE=str(made / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_EE_LIVE=str(made / "ee"),
                   PS2_VU_CXX=shutil.which("clang++-18") or "clang++", PS2_FRAME_LOG="frames.txt", PS2_FIELD_LINES="1",
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if args.software:
            env["PS2_GS"] = "cpu"
        command = [runner, GAME / "disc" / disc["program"], "--disc", GAME / "disc.iso", "--ntsc", "--load-state", state,
                   "--frames", str(end), "--window", "--game-dir", folder, "--quick-dir", folder, "--no-record",
                   "--misses", "misses.txt", *pad]
        ticks = Ticks()
        ticks.start()
        with (folder / "run.log").open("wb") as log:
            subprocess.run([str(c) for c in command], cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT, check=True,
                           timeout=90 if args.ready else 600, preexec_fn=(lambda: os.sched_setaffinity(0, cores)) if cores and usable(cores) else None)
        gap = ticks.stop()
        text = (folder / "run.log").read_text(errors="replace")
        stop = re.search(rf"stopped after {end} frames, (\d+) cycles: frame limit reached", text)
        misses = folder / "misses.txt"
        if not stop or (not args.software and "on Vulkan" not in text) or misses.exists() and misses.stat().st_size:
            raise RuntimeError(f"incomplete run or no graphics card: {folder / 'run.log'}")
        if "[state] loaded" not in text or late_shaders(text):
            raise RuntimeError(f"{name}: shaders were built while the game ran: {late_shaders(text)[:3]}")
        cycles = results.setdefault("guest_cycles", {}).setdefault(scene, int(stop[1]))
        if int(stop[1]) != cycles:
            raise RuntimeError(f"{name}: ended at guest cycle {stop[1]}, the first run at {cycles}")
        rows = [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]]
        return rows[LOADING:], gap

    for scene in args.scenes if not args.ready else ():
        for scale in args.scales:
            for attempt in range(1, 5):
                before = compiled()
                rows, _ = run(f"prepare-{scene}-{scale}x-{attempt}", scene, scale)
                print(f"prepare {scene} {scale}x, run {attempt}: {len(compiled() - before)} new compiled pieces", flush=True)
                if compiled() == before and not sum(int(row[6]) for row in rows):
                    break
            else:
                raise RuntimeError("the fourth unmeasured run still compiled something")
    if args.fill:
        return

    def timed(name, scene, scale, cores):
        ready, right = compiled(), usable(cores)
        for _ in range(3):
            shutil.rmtree(out / name, ignore_errors=True)
            rows, gap = run(name, scene, scale, cores)
            if gap < PAUSE:
                break
            print(f"{name}: paused for {gap:.1f} s, measuring again", flush=True)
        else:
            raise RuntimeError(f"{name}: paused three times")
        if compiled() != ready or sum(int(row[6]) for row in rows):
            raise RuntimeError(f"{name}: compiled or interpreted something while measuring: {sorted(compiled() - ready)[:5]}")
        if not right or not usable(cores):
            print(f"WRONG CORES {name}: wanted {cores}, allowed {sorted(os.sched_getaffinity(0))}; the next line does not count", flush=True)
        results[name] = measure(rows) | {"right_cores": right and usable(cores), "load": round(os.getloadavg()[0], 1)}
        print(name, json.dumps(results[name]), flush=True)
        (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")

    for scale in args.scales:
        for count in args.cores:
            cores = allowed[:count] if count else allowed
            for scene in args.scenes:
                try:
                    timed(f"{scene}-{len(cores)}-cores-{scale}x", scene, scale, cores)
                except (RuntimeError, OSError, subprocess.SubprocessError) as error:
                    if not args.ready:
                        raise
                    print(f"FAILED {error}", flush=True)
    results["load_after"] = os.getloadavg()
    results["compiled_pieces"] = len(compiled())
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(f"load {results['load_before'][0]:.1f} before, {results['load_after'][0]:.1f} after; per-frame figures: {out}/*/frames.txt")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"perf: {error}")
