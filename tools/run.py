"""Run one headless route segment and save its captures, hashes, state and log in local/runs/NAME.

Segments start from a saved state, so long routes need not be replayed and independent branches can run side by side.
Frame numbers are absolute, also after --from. Exit status 1 means that the guest stopped early or no picture appeared.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "local/backend"
BUILD = "native-wangan-midnight"
GAME = BACKEND / "games/wangan-midnight"


def sheet(files, target, columns):
    from PIL import Image, ImageDraw
    width, height = 320, 240
    rows = (len(files) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * width, rows * (height + 14)))
    draw = ImageDraw.Draw(canvas)
    for i, path in enumerate(files):
        x, y = i % columns * width, i // columns * (height + 14)
        canvas.paste(Image.open(path).resize((width, height)), (x, y + 14))
        draw.text((x + 2, y + 1), path.stem.split("_")[-1], fill=(255, 255, 0))
    canvas.save(target)


def pad_options(path, first=0, last=None):
    """Recorded pad input as runner options, for the frames from first to last."""
    rows = [tuple(map(int, row.split())) for row in Path(path).read_text().splitlines()]
    options = []
    for (frame, buttons, stick), end in zip(rows, [row[0] for row in rows[1:]] + [rows[-1][0] + 1]):
        frame, end = max(frame, first), end if last is None else min(end, last + 1)
        if frame >= end:
            continue
        if buttons:
            options += ["--press", f"{frame}:{'+'.join(name for bit, name in ((14, 'cross'), (15, 'square')) if buttons >> bit & 1)}:{end - frame}"]
        options += ["--axis", f"{frame}:lx:{stick}:{end - frame}"]
    return options


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--from", dest="state", help="NAME of the run whose state to continue")
    parser.add_argument("--frames", type=int, required=True, help="last frame")
    parser.add_argument("--every", type=int, default=120, help="save a picture every so many frames; 0 saves none, so that a window shows what a player sees")
    parser.add_argument("--press", action="append", default=[], metavar="FRAME:BUTTON[:FRAMES]")
    parser.add_argument("--axis", action="append", default=[])
    parser.add_argument("--inputs", type=Path, help='recorded pad input, "frame buttons left-stick-x" per change, replayed without the hook')
    parser.add_argument("--save", type=int, metavar="FRAME", help="save a state at this frame")
    parser.add_argument("--columns", type=int, default=5)
    parser.add_argument("--live", action="store_true", help="translate unknown EE code during the run instead of stopping")
    parser.add_argument("--card", help="start with a copy of this run's memory card, for example after a cold boot")
    parser.add_argument("--skip-draw", action="store_true", help="draw only around captures: much faster, captures may differ slightly")
    parser.add_argument("--gpu", action="store_true", help="render on the graphics card; needs a gpu slot")
    parser.add_argument("--sound", action="store_true", help="write everything the sound chip puts out to chip.wav")
    parser.add_argument("--pilot", help="arguments for tools/pilot.py, which sets the pad through the PS2_DRIVE hook")
    parser.add_argument("--build", default=BUILD, help="another folder below local/backend/build, or with a / in it the folder of a finished player setup")
    parser.add_argument("--timeout", type=int, default=1500)
    parser.add_argument("--set", action="append", default=[], metavar="PS2_NAME=VALUE", help="setting of the runner")
    parser.add_argument("--trace", action="append", default=[], help="extra runner flag, e.g. --trace=--trace-iop")
    args = parser.parse_args()
    out = ROOT / "local/runs" / args.name
    if out.exists():
        parser.error(f"{out} exists; choose a new name")
    out.mkdir(parents=True)
    disc = json.loads((ROOT / "local/disc.json").read_text())
    player = ROOT / args.build if "/" in args.build else None
    runner = player / "build/ps2run" if player else BACKEND / "build" / args.build / "ps2run"
    command = [runner, GAME / "disc" / disc["program"], "--disc", GAME / "disc.iso", "--ntsc", "--game-dir", GAME,
               "--frames", str(args.frames), *(("--frame-every", str(args.every), "--frames-dir", out) if args.every else ()),
               "--misses", out / "misses.txt", "--memcard", out / "card.ps2", "--rtc", "1000000000", "--no-record", *args.trace]
    if args.card:
        shutil.copyfile(ROOT / "local/runs" / args.card / "card.ps2", out / "card.ps2")
    if args.state:
        source = ROOT / "local/runs" / args.state
        if not args.card and (source / "card.ps2").exists():  # an untouched card is never written
            shutil.copyfile(source / "card.ps2", out / "card.ps2")
        command += ["--load-state", source / "route.state"]
    if args.save:
        command += ["--save-state", f"{args.save}:{out / 'route.state'}"]
    if args.inputs:
        command += pad_options(args.inputs)
    for flag, values in (("--press", args.press), ("--axis", args.axis)):
        for value in values:
            command += [flag, value]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    # The shared server keeps the graphics card for "gpu" jobs. The software renderer is also the deterministic reference.
    if args.skip_draw:  # patches/test-skip-draw.patch
        env["PS2_TEST_DRAW_EVERY"] = str(args.every)
    env.update(PS2_GS="gpu" if args.gpu else "soft", PS2_VU_RECORD=str(GAME / "vu1"), PS2_VU0_RECORD=str(GAME / "vu0"),
               PS2_EE_LIVE=str(ROOT / ("local/ee" if Path(args.build).name == BUILD else f"local/ee-{args.build}")) if args.live and not player else "0")
    if player:  # as tools/desktop.py starts it
        env.update(PS2_VU_LIVE=str(player / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_CXX=os.environ.get("CXX") or shutil.which("clang++") or shutil.which("clang++-18"))
    env.update(value.split("=", 1) for value in args.set)
    if args.sound:
        env["PS2_DUMP_AUDIO"] = str(out / "chip.wav")
    pilot = None
    if args.pilot:
        for pipe in ("commands", "replies"):
            os.mkfifo(out / pipe)
        env["PS2_DRIVE"] = f"{out / 'commands'},{out / 'replies'}"
        with (out / "pilot.log").open("wb") as log:
            pilot = subprocess.Popen([sys.executable, "-X", "utf8", "-B", ROOT / "tools/pilot.py", out, *args.pilot.split()], stdout=log, stderr=log)
    began = time.monotonic()
    with (out / "run.log").open("wb") as log:
        try:  # the timeout also ends a run whose pilot hangs or never opened its pipe
            code = subprocess.run(command, cwd=out, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout).returncode
        finally:
            if pilot:
                try:
                    pilot.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    pilot.kill()
    text = (out / "run.log").read_text(errors="replace")
    stop = re.search(r"\[ee\] (?:stopped after|halted).*", text)
    files = sorted(out.glob("frame_*.ppm"))
    (out / "SHA256SUMS").write_text("".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in files))
    # A black or single-colour run still reaches the frame limit; never report that as a success.
    visible = [f.name for f in files if len(set(f.read_bytes()[15:])) > 1]
    if files:
        sheet(files, out / "sheet.png", args.columns)
    misses = (out / "misses.txt").read_text().split() if (out / "misses.txt").exists() else []
    complete = bool(stop) and "frame limit reached" in stop[0]
    print(f"{args.name}: exit {code}, {stop[0] if stop else 'no stop line'}, {len(files)} captures "
          f"({len({l[:64] for l in (out / 'SHA256SUMS').read_text().splitlines()})} distinct, {len(visible)} with a picture), misses {misses[:8]}, {time.monotonic() - began:.0f} s")
    sys.exit(0 if complete and not code and visible and not misses else 1)


if __name__ == "__main__":
    main()
