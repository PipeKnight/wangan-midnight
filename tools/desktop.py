"""Build Wangan Midnight from the player's own disc image and play it: window, controllers, memory card.

The first start (or --prepare) translates and compiles the game, then plays the start of a race unseen so that every vector program is
compiled before the player needs it. Later starts verify the files and go straight to the game."""
import argparse
import contextlib
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # an isolated Python does not add it
import backend
from build import EXE, ROOT
import disc as discs
import disc_report
import linux_tools
import together

TITLE = "Wangan Midnight"
DATA = "WANGAN_MIDNIGHT_DATA"
CARD = "WanganMidnight.ps2"
LIB = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
# From power-on with a blank card through name entry into the first battle of the story.
ROUTES = {"prepare": 9000}
MOMENT = 5  # seconds that a start waits for the end of the last one
QUIET = 5  # seconds without news before the setup reports the next step that is done
# Pressures between which the game goes from no reaction to full throttle, then the same for the brake, measured with tools/pilot.py
# (docs/STATUS.md). The analog triggers are spread over them, so that their whole travel counts.
PEDALS = "20-60,8-128"
ENTRIES = ROOT / "tools/entries.txt"  # code addresses the translator cannot find by itself
RUNNER = "build/ps2run" + EXE
PAD_LIST = ROOT / "third_party/gamecontrollerdb/gamecontrollerdb.txt"  # button layouts of controllers that SDL does not know


class WrongDisc(ValueError):
    pass


class Running(RuntimeError):
    """The game or its setup is running already. The exit code says so to packaging/kit/StartProgram.cs."""
    CODE = 3


def progress(part, text):
    """RecompLauncher shows these lines during its setup step."""
    print(f"progress {part:.2f} {text}", flush=True)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as file:
        while block := file.read(1 << 20):
            value.update(block)
    return value.hexdigest()


@contextmanager
def locked(folder):
    """One setup or game at a time. A start right after the end of the last one waits a moment for it."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "setup.lock").open("a+b") as handle:
        deadline = time.monotonic() + MOMENT
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise Running("The game or its setup is already running. Close it before you start it again")
                time.sleep(0.2)
        yield


class Log:
    """What the setup prints also goes to a file: a launcher may show only that it failed."""
    def __init__(self, path):
        self.path, self.screen = path, sys.stdout

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", encoding="utf-8", errors="replace")
        self.file.write(f"{TITLE} {version()}, setup, {time.strftime('%Y-%m-%d %H:%M:%S')}\n{system()}\n")
        sys.stdout = self
        return self

    def write(self, text):
        self.file.write(text)
        self.file.flush()
        return self.screen.write(text)

    def flush(self):
        self.screen.flush()

    def __exit__(self, kind, error, trace):
        sys.stdout = self.screen
        if error:
            reason = " ".join(str(error).split()) or kind.__name__
            self.file.write(f"The setup stopped: {reason}\n")  # StartProgram.cs shows the last line that begins like this
        self.file.close()
        if error:
            print(f"Setup log: {self.path}", flush=True)


def version():
    file = ROOT / "VERSION"
    return file.read_text().strip() if file.is_file() else "source"


def system():
    """The system, processor count and memory, for the setup log. Nothing that names the player."""
    try:
        name = re.search(r'^PRETTY_NAME="?([^"\n]*)', Path("/etc/os-release").read_text(), re.M)[1]
    except (OSError, TypeError):
        name = platform.platform()
    free = available_memory()
    return f"{name}, {platform.machine()}, {os.cpu_count()} processors" + (f", {free >> 20} MB of memory free" if free else "")


def available_memory():
    try:
        return int(re.search(r"^MemAvailable:\s*(\d+) kB", Path("/proc/meminfo").read_text(), re.M)[1]) << 10
    except (OSError, TypeError):
        return None


def compile_jobs():
    """Six at most. The largest compiler process seen took 350 MB, so each gets 512 MB of the free memory."""
    free = available_memory()
    return max(1, min(6, os.cpu_count() or 1, free // (512 << 20) if free else 6))


def installed(slot):
    try:
        receipt = json.loads((slot / "ready.json").read_text())
        return RUNNER in receipt and all(digest(slot / name) == value for name, value in receipt.items())
    except (OSError, ValueError, AttributeError):
        return False


def environment(slot, compiler, api="auto"):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(slot / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_CXX=str(compiler),
               PS2_WHEEL_FFB="off", PS2_WINDOW_TITLE=TITLE, PS2_NO_LOG_COPY="1",
               PS2_DISC_TYPE="cd",  # the game came on a CD and accepts nothing else
               PS2_FIELD_LINES="1", PS2_FIELD_MOTION="2")  # the game splits its text over two fields and moves in both; see docs/STATUS.md
    if api == "software":
        env["PS2_GS"] = "cpu"
    elif api != "auto":
        env["PS2_GPU_BACKEND"] = api
    return env


def watch(command, env, stream, look=lambda: None, timeout=3600):
    """together.run() that calls look() once a second while the program runs. However long that takes, it may go on as long as something moves: what look()
    returns, or the size of the log. After `timeout` seconds without either it is ended. Only the seconds spent here count, not those of a sleeping computer."""
    with together.started(command, env=env, stdout=stream, stderr=subprocess.STDOUT) as part:
        seen, still = None, 0
        while part.poll() is None:
            now = look(), os.fstat(stream.fileno()).st_size
            seen, still = now, 0 if now != seen else still
            try:
                part.wait(1)
            except subprocess.TimeoutExpired:
                still += 1
                if still >= timeout:
                    raise
    if part.returncode:
        raise subprocess.CalledProcessError(part.returncode, command[0])


def picture_reached(folder):
    """How far an unseen race is: the number of the last picture that the game wrote. The ones before it are deleted."""
    done = sorted((int(re.sub(r"\D", "", file.stem)), file) for file in folder.glob("*.ppm"))
    for _, file in done[:-1]:  # the last one can still be open
        with contextlib.suppress(OSError):
            file.unlink()
    return done[-1][0] if done else 0


def warm(slot, command, compiler):
    """Compile the vector programs. The software renderer draws only now and then, so no graphics card is needed."""
    (slot / "vu").mkdir(exist_ok=True)
    env = environment(slot, compiler, "software")
    env.update(PS2_TEST_DRAW_EVERY="1000", PS2_VU_LIVE_PRIORITY="normal", PS2_VU_LIVE_JOBS="2")
    programs = 0
    steps = [(0.75 + 0.23 * i / len(ROUTES), name, frames) for i, (name, frames) in enumerate(ROUTES.items())]
    for part, name, frames in (*steps, (0.98, "reload", 1)):
        progress(part, "Checking the vector programs" if name == "reload" else "Preparing the vector programs")
        presses = []
        if name in ROUTES:
            for line in (ROOT / f"tests/{name}.route").read_text().splitlines():
                step = line.split("#")[0].strip()
                if step:  # FRAME:BUTTON:FRAMES or FRAME:STICK:VALUE:FRAMES
                    presses += ["--axis" if step.count(":") == 3 else "--press", step]
        with tempfile.TemporaryDirectory(dir=slot) as temp:
            log = slot / f"warm-{name}.log"
            reached, news = 0, time.monotonic()

            def look():  # minutes pass here on a slow computer; without a sign of life they look like a hang. Returns what moves, for watch()
                nonlocal reached, news
                picture = max(reached, picture_reached(Path(temp)))
                if picture > reached and time.monotonic() - news >= QUIET:
                    progress(part + 0.23 / len(ROUTES) * picture / frames, f"Playing the start of a race unseen, picture {picture} of {frames}")
                    news = time.monotonic()
                reached = picture
                return picture
            with log.open("wb") as stream:
                watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt",
                              "--memcard", str(Path(temp) / "card.ps2"), "--rtc", "1000000000",  # the clock the route was recorded with
                              "--frames", str(frames), *(["--frames-dir", temp, "--frame-every", "100"] if name in ROUTES else []), *presses], env, stream, look)
            missed = (Path(temp) / "misses.txt").exists()
        text = log.read_text(errors="replace")
        if missed or f"stopped after {frames} frames" not in text or "frame limit reached" not in text:
            raise RuntimeError(f"The game stopped early while preparing; see {log}")
        if "did not finish compiling" in text or "building failed" in text:
            raise RuntimeError(f"A vector program could not be compiled; see {log}")
        programs += sum(int(n) for n in re.findall(r"\] (\d+) new vector programs compiled in ", text))
    loaded = re.search(r"\] loaded (\d+) compiled vector programs from ", text)
    if not programs or not loaded or int(loaded[1]) != programs:
        raise RuntimeError(f"{programs} vector programs were compiled, but the next start loaded {loaded[1] if loaded else 'none'}")
    print(f"{programs} vector programs ready", flush=True)


def prepare_programs(slot, command, compiler):
    """warm(), but the game is built already, so a preparation that fails must not stop the setup: the game compiles what is missing while it runs."""
    try:
        warm(slot, command, compiler)
        return True
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        shutil.rmtree(slot / "vu", ignore_errors=True)  # may hold a half-written library
        (slot / "vu").mkdir(exist_ok=True)
        print(f"{error}\nThe vector programs could not be prepared. The setup goes on, and the game compiles them while you play, so it stutters at first", flush=True)
        return False


def warm_card(slot, command, compiler, api="auto"):
    """Let the graphics driver compile the game's shaders now. Otherwise it does so at the first start, behind a black window. The driver keeps them
    for later starts, if it has a cache; NVIDIA's on Linux keeps them apart by DISPLAY, so the environment stays as it is. Never a reason to fail."""
    progress(0.99, "Preparing the graphics card")
    env = environment(slot, compiler, api)
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_NO_SDL_PICTURE="1")  # no window, but the card draws
    if sys.platform == "darwin":
        env["PS2_SDL_RENDERER"] = "1"  # SDL has no Metal window without a screen; the card's programs are made all the same
    log = slot / "warm-card.log"
    try:
        with tempfile.TemporaryDirectory(dir=slot, ignore_cleanup_errors=True) as temp, log.open("wb") as stream:
            watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--window",
                   "--frames", "2"], env, stream, timeout=180)
        text = log.read_text(errors="replace")
        if "using the software renderer" in text:
            print(f"No graphics card with {'Metal' if sys.platform == 'darwin' else 'Direct3D 12 or Vulkan' if os.name == 'nt' else 'Vulkan'} could be used. The processor will draw the picture, which is too slow to play", flush=True)
            return
        ready = "stopped after 2 frames" in text and re.search(r"^\[gpu\] .* on (Vulkan|Direct3D 12|Metal)$", text, re.M) and "FAILED" not in text
    except (OSError, subprocess.SubprocessError):
        ready = False
    print("Graphics card ready" if ready else f"The graphics card was not prepared, so the first start can take longer; see {log}", flush=True)


def runner_command(slot, info, image):
    return [str(slot / RUNNER), str(slot / "game" / info["program"]), "--disc", str(image), info["video"]]


def compiler_version(compiler):
    return subprocess.check_output([compiler, "--version"], stdin=subprocess.DEVNULL)


def start_game(command, env, folder, log):
    # A launcher without a console can leave an unusable number as our standard input. Windows then refuses every start
    # that redirects its output (WinError 50 or 6), so every start here names its input.
    with log.open("wb") as stream:
        return subprocess.run(command, env=env, cwd=folder, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode


def slot_for(base, elf):
    """The folder of the build that belongs to this game, this version and this compiler; None without a compiler."""
    compiler = shutil.which(os.environ.get("CXX", "clang++"))
    if not compiler:
        return None, None
    key = hashlib.sha256(elf)
    key.update(backend.revision().encode())
    key.update(compiler_version(compiler))
    for name in ("build.py", "disc.py", "desktop.py", "linux_tools.py", "entries.txt", "program.txt"):
        key.update((ROOT / "tools" / name).read_bytes())
    return base / key.hexdigest()[:20], compiler


def setup(args):
    base = args.setup_dir
    try:
        source = discs.Disc(args.disc)
        serial, program, elf, _ = discs.identify(source)
        note = discs.known(elf)
    except ValueError as error:
        disc_report.show(args.disc)  # says in the log which disc it was
        raise WrongDisc(error)
    if note:
        print(note, flush=True)
    if sys.platform == "linux":
        linux_tools.use(base)
    slot, compiler = slot_for(base, elf)
    info = {"program": program, "video": discs.EDITIONS[serial], "quick": discs.quick_folder(elf)}
    image = args.disc
    if source.stride != 2048:  # raw CD sectors: kept once as a plain image, whatever the build
        image = base / f"{serial}-{hashlib.sha256(source.volume + elf).hexdigest()[:12]}.iso"
    if slot and installed(slot) and (image == args.disc or image.is_file()):
        print("Using the verified build", flush=True)
        return slot, info, image, compiler
    if args.direct:
        raise RuntimeError("The game is not prepared yet, or its files changed; run --prepare")
    if sys.platform == "linux":
        linux_tools.provide(base, lambda part, text: progress(0.01 + 0.02 * part, text))
        slot, compiler = slot_for(base, elf)
    elif missing := [name for name, tool in (("Clang (clang++)", compiler), ("CMake", shutil.which("cmake")), ("Ninja", shutil.which("ninja"))) if not tool]:
        raise RuntimeError(f"This system lacks {', '.join(missing)}. The setup needs them to compile the game; the README says how to install them")
    progress(0.03, f"Reading {TITLE} {serial}")
    discs.prepare(source, slot / "game", args.disc, image)
    (slot / "ready.json").unlink(missing_ok=True)
    progress(0.04, "Translating the game")
    with together.started([sys.executable, "-I", "-X", "utf8", "-B", ROOT / "tools/build.py", "--work", slot, "--downloads", base / "downloads", "--jobs", str(args.jobs),
                           "--entries", ENTRIES, "--cpu", args.cpu], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as build:
        shown = 0.0
        for line in build.stdout:
            step = re.match(r"\[(\d+)/(\d+)\] ", line)
            if not step:
                print(line, end="", flush=True)
            elif int(step[2]) > 80 and int(step[1]) / int(step[2]) >= shown + 0.01:  # the runner, not the small translator
                shown = int(step[1]) / int(step[2])
                progress(0.05 + 0.68 * shown, f"Compiling the game, {step[1]} of {step[2]}")
        build.wait()  # its output ends a moment before it does; leaving the block then would end it by force
    if build.returncode:
        raise RuntimeError("The game could not be built; the messages above say why")
    if (slot / "vu").exists():
        shutil.rmtree(slot / "vu")  # may hold a half-written library from an interrupted setup
    prepare_programs(slot, runner_command(slot, info, image), compiler)
    if args.api != "software":
        warm_card(slot, runner_command(slot, info, image), compiler, args.api)
    files = [slot / RUNNER, slot / "game" / program, *(slot / "build").glob("*.dll"), *(slot / "vu").glob("*" + LIB)]
    part = slot / "ready.part"
    part.write_text(json.dumps({f.relative_to(slot).as_posix(): digest(f) for f in files}, indent=2))
    part.replace(slot / "ready.json")
    for old in base.glob("*/ready.json"):  # an update leaves the former build unused
        if old.parent != slot and re.fullmatch("[0-9a-f]{20}", old.parent.name):
            shutil.rmtree(old.parent, ignore_errors=True)
    return slot, info, image, compiler


def play(args, slot, info, image, compiler):
    data = args.data_dir
    (data / "logs").mkdir(parents=True, exist_ok=True)
    quick = data / info["quick"]
    quick.mkdir(exist_ok=True)
    env = environment(slot, compiler, args.api)
    env.update(PS2_KEYS=str(data / "keys.ini"), PS2_PAD_PROFILE=args.controls, PS2_PAD_PEDAL_RANGE=PEDALS, PS2_PAD_LIST=str(PAD_LIST),
               PS2_PAD_EMPTY="0")  # this game never pauses for a lost controller, so it need not see an empty port; see docs/STATUS.md
    if args.size:
        env["PS2_WINDOW_SIZE"] = args.size
    if args.picture:
        env.update(PS2_PICTURE_FORMAT=args.picture, PS2_PICTURE_FORMAT_KEEP="1" if args.remember_picture else "0")
    if args.presentation == "sdl":
        env["PS2_SDL_RENDERER"] = "1"
    if args.vsync:
        env.update(PS2_PRESENT_MODE="fifo" if args.vsync == "on" else "immediate", SDL_RENDER_VSYNC="1" if args.vsync == "on" else "0")
    if args.scale == "low-spec":
        env.update(PS2_AUTO_SCALE="0", PS2_SCALE="1", PS2_NO_VU_THREAD="1", PS2_HW_CHECK_THREADS="0", PS2_VU_LIVE_JOBS="1")
    elif args.scale:
        env.update(PS2_SCALE="2" if args.scale == "auto" else args.scale, PS2_AUTO_SCALE="1" if args.scale == "auto" else "0")
    command = [*runner_command(slot, info, image), "--game-dir", str(data), "--quick-dir", str(quick),
               "--fullscreen" if args.fullscreen else "--window"]
    if not args.no_card:
        command += ["--memcard", str(data / CARD)]
    if args.frames:
        command += ["--frames", str(args.frames), "--no-record"]
    log = data / "logs" / (time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}.log")
    print(f"Session log: {log}", flush=True)
    code = start_game(command, env, data, log)
    if code:
        raise RuntimeError(f"The game ended with an error ({code}); see {log}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--disc", type=Path, required=True, help="your disc image: .iso, or .bin with raw CD sectors")
    p.add_argument("--data-dir", type=Path, default=Path(os.environ.get(DATA, ROOT / "local/player")), help="memory card, keys, quick saves, logs")
    p.add_argument("--setup-dir", type=Path, help="the compiled game; default: cache/setup in the data folder")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--inspect-disc", action="store_true", help="only check the disc image")
    mode.add_argument("--prepare", action="store_true", help="set the game up without starting it")
    mode.add_argument("--direct", action="store_true", help="start a prepared game; never build")
    p.add_argument("--jobs", type=int, default=compile_jobs(), help="compile jobs at the same time")
    p.add_argument("--cpu", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto")
    p.add_argument("--api", choices=("auto", "vulkan", "dx12", "software"), default="auto")
    p.add_argument("--presentation", choices=("standard", "sdl"), default="standard")
    p.add_argument("--controls", choices=("classic", "racing-triggers", "wheel"), default="classic")
    p.add_argument("--scale", choices=("auto", "1", "2", "3", "4", "low-spec"), help="default: the choice in the F1 menu")
    picture = p.add_mutually_exclusive_group()  # without one the choice in the F1 menu counts, 4:3 at first
    for option, word in (("--original-aspect", "4:3"), ("--widescreen", "16:9"), ("--wide-camera", "wide")):
        picture.add_argument(option, dest="picture", action="store_const", const=word)
    p.add_argument("--remember-picture", action="store_true", help="keep this picture format, as if it were chosen in the F1 menu")
    p.add_argument("--size", metavar="WIDTHxHEIGHT")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--vsync", choices=("on", "off"))
    p.add_argument("--no-card", action="store_true")
    p.add_argument("--frames", type=int, help="stop after this many frames")
    args = p.parse_args()
    size = re.fullmatch(r"(\d{3,4})x(\d{3,4})", args.size) if args.size else None
    if args.size and not (size and 320 <= int(size[1]) <= 7680 and 240 <= int(size[2]) <= 4320):
        p.error("--size takes a window size such as 1280x960")
    if args.jobs < 1 or (args.frames is not None and args.frames < 1):
        p.error("--jobs and --frames take positive numbers")
    args.disc = args.disc.resolve(strict=True)
    if args.inspect_disc:
        serial, _, elf, _ = discs.identify(discs.Disc(args.disc))
        discs.known(elf)
        print(serial)
        return
    args.data_dir = args.data_dir.resolve()
    args.setup_dir = (args.setup_dir or args.data_dir / "cache/setup").resolve()
    with locked(args.setup_dir):
        if args.direct:
            ready = setup(args)
        else:
            with Log(args.data_dir / "logs" / time.strftime("setup-%Y%m%d-%H%M%S.log")):
                ready = setup(args)
        if not args.prepare:
            play(args, *ready)


if __name__ == "__main__":
    try:
        main()
    except WrongDisc as error:
        if "--prepare" in sys.argv:
            print(f"wrong-input game {error}", flush=True)
        sys.exit(f"{TITLE}: Error: {error}")
    except Running as error:
        print(f"{TITLE}: Error: {error}", file=sys.stderr, flush=True)
        sys.exit(Running.CODE)
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"{TITLE}: Error: {error}")
