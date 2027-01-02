"""Checks of the disc reader and the player's options with made-up images. No game data."""
import base64
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import disc


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SLPS_201.85", elf=b"\x7fELF" + bytes(100), gap=0):
    """gap: sectors in front of SYSTEM.CNF. The root directory then gives its size in bytes, as on the real disc, not in whole sectors."""
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = NTSC\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    struct.pack_into("<I", volume, 80, 21 + gap)
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19 + gap, len(cnf)) + record(serial + b";1", 20 + gap, len(elf))
    volume[156:156 + 34] = record(b"\0", 18, len(folder) if gap else 2048, 2)
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), folder.ljust(2048, b"\0"), *[bytes(2048)] * gap, *(d.ljust(2048, b"\0") for d in (cnf, elf))]


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def image(self, name, data, before=0, after=0):
        path = self.folder / name
        path.write_bytes(b"".join(b"\xAA" * before + s + b"\xBB" * after for s in data))
        return path

    def test_plain_and_raw_images_give_the_same_disc(self):
        plain = self.image("plain.iso", sectors())
        for name, before, after in (("mode2.bin", 24, 280), ("mode1.bin", 16, 288), ("sub.bin", 24, 376)):
            source = disc.Disc(self.image(name, sectors(), before, after))
            self.assertEqual(disc.identify(source)[:2], ("SLPS-20185", "SLPS_201.85"))
            info = disc.prepare(source, self.folder / name[:-4], source.file.name)
            self.assertEqual(Path(info["image"]).read_bytes(), plain.read_bytes())
            source.file.close()
        source = disc.Disc(self.image("far.iso", sectors(gap=3000)))
        self.assertEqual(disc.identify(source)[0], "SLPS-20185")
        source.file.close()
        source = disc.Disc(plain)
        self.assertEqual(disc.prepare(source, self.folder / "game", plain)["image"], str(plain.resolve()))
        source.file.close()

    def test_other_and_damaged_images_are_refused(self):
        other = disc.Disc(self.image("other.iso", sectors(b"SLES_000.01")))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.file.close()
        with self.assertRaisesRegex(ValueError, "not a plain disc image"):
            disc.Disc(self.image("empty.iso", [bytes(2048)] * 20))
        short = disc.Disc(self.image("short.iso", sectors()[:20]))
        with self.assertRaisesRegex(ValueError, "truncated"):
            disc.identify(short)
        short.file.close()


class Program(unittest.TestCase):
    def test_only_the_known_program_is_accepted(self):
        with self.assertRaisesRegex(ValueError, "another version"):
            disc.known(b"\x7fELF" + bytes(100))

    def test_the_cd_its_dvd_copies_and_small_changes_are_one_version(self):
        made = b"".join(struct.pack("<I", i * 2654435761 % 2**32) for i in range(2084016 // 4))  # a made-up program of the game's size
        cd = disc.as_on_cd(made)
        sums = b"".join(struct.pack("<I", zlib.crc32(cd[i:i + 1024])) for i in range(0, len(cd), 1024))
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "program.txt").write_text(base64.b64encode(sums).decode())
            with mock.patch.multiple(disc, PROGRAM=hashlib.sha256(cd).hexdigest(), __file__=str(Path(temp) / "disc.py")):
                self.assertIsNone(disc.known(cd))
                dvd = bytearray(cd)
                struct.pack_into("<I", dvd, 0x310D4, 0x24100002)
                struct.pack_into("<I", dvd, 0x31774, 0x24020012)
                self.assertIsNone(disc.known(bytes(dvd)))
                self.assertEqual((disc.quick_folder(cd), disc.quick_folder(bytes(dvd))), ("CD", "."))  # a quick save fits only its own kind
                dvd[0x100000] ^= 1
                self.assertIn("0x100000", disc.known(bytes(dvd)))
                for i in range(0, 17 * 5000, 5000):
                    dvd[0x120000 + i] ^= 1
                for other in (bytes(dvd), cd[4:] + bytes(4), cd + bytes(2048)):  # changed in many places, moved, longer
                    with self.assertRaisesRegex(ValueError, "another version"):
                        disc.known(other)

    def test_a_refused_disc_is_described(self):
        import disc_report
        with tempfile.TemporaryDirectory(prefix="private name ") as temp:
            path = Path(temp) / "game.bin"
            elf = b"\x7fELF" + struct.pack("<2I", 0x12345678, 0x0F0F0F0F)
            path.write_bytes(b"".join(b"\xAA" * 24 + s + b"\xBB" * 280 for s in sectors(elf=elf)))
            said = "\n".join(disc_report.lines(path))
            for part in ("sectors of 2352 bytes, data at 24", "SLPS_201.85;1, version 1.01", hashlib.sha256(elf).hexdigest(),
                         f"CRC {0x464C457F ^ 0x12345678 ^ 0x0F0F0F0F:08X}", hashlib.sha1(path.read_bytes()).hexdigest()):
                self.assertIn(part, said)
            self.assertNotIn("private", said)
            for name, data in (("empty", b""), ("other", b"MComprHD" + bytes(100)), ("cut", path.read_bytes()[:2352 * 19])):
                (Path(temp) / name).write_bytes(data)
                self.assertIn("image MD5", disc_report.lines(Path(temp) / name)[-1])


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = "".join((ROOT / "packaging" / name).read_text(encoding="utf-8") for name in ("Launcher.cs", "kit/StartProgram.cs"))
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here."""
        import package
        scripts = [name for name in package.TOOLS if name.endswith(".py")]
        self.assertIn("tools/build.py", scripts)
        for name in scripts:
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and text.endswith("The setup stopped: a reason\n") and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_a_second_start_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            folder, real = Path(temp) / "setup", desktop.MOMENT
            second = "import sys; sys.path.insert(0, 'tools'); import desktop; desktop.MOMENT = 0.3\nwith desktop.locked(desktop.Path(sys.argv[1])): print('in')"
            with desktop.locked(folder):
                held = subprocess.run([sys.executable, "-B", "-c", second, folder], cwd=ROOT, capture_output=True, text=True)
                disc = Path(temp) / "disc.iso"
                disc.write_bytes(b"")
                whole = subprocess.run([sys.executable, "-B", ROOT / "tools/desktop.py", "--direct", "--disc", disc, "--data-dir", temp, "--setup-dir", folder], capture_output=True, text=True)
            free = subprocess.run([sys.executable, "-B", "-c", second, folder], cwd=ROOT, capture_output=True, text=True)
            self.assertTrue(held.returncode and "already running" in held.stderr and "in" not in held.stdout.split(), held)
            self.assertTrue(whole.returncode == 3 and "already running" in whole.stderr, whole)
            self.assertEqual((free.returncode, free.stdout.strip()), (0, "in"), free)

    def test_the_start_window_offers_what_exists(self):
        """Its settings are options of desktop.py or lines of keys.ini with the words of the patched runtime."""
        window = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        own = re.findall(r"\|(--[a-z-]+)(?: ([a-z-]+))?\"", window)
        self.assertEqual(len(own), 3)
        for option, word in own:
            self.assertIn(option, options)
            self.assertIn(word, options)
        lines = re.findall(r'"setting\\t(\w+)\\t', window)
        self.assertEqual(lines, ["picture_format", "scale", "vsync", "less_lag"])
        patches = "".join((ROOT / "patches" / name).read_text(encoding="utf-8") for name in ("f1-display-settings.patch", "wide-race.patch"))
        self.assertIn('{"4:3", "16:9", "wide"}', patches)
        for name in ("pictureformat", "vsync", "lesslag"):
            self.assertIn(f'name == "{name}"', patches)

    def test_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"]):
                (Path(temp) / "vu").mkdir(exist_ok=True)
                (Path(temp) / "vu/half.so").write_text("half")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertFalse(desktop.prepare_programs(Path(temp), command, "clang++"))
                self.assertIn("The setup goes on", out.getvalue())
                self.assertEqual(list((Path(temp) / "vu").iterdir()), [])

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_the_setup_says_what_the_card_did(self):
        card, end = "[gpu] A card (driver) on Vulkan", "[ee] stopped after 2 frames, 9830400 cycles: frame limit reached"
        for lines, said in (((card, end), "Graphics card ready"), ((card,), "was not prepared"), ((card, "[gpu] 3 programs FAILED", end), "was not prepared"),
                            (("[gs] WebGPU unavailable, using the software renderer", end), "too slow to play")):
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as out:
                desktop.warm_card(Path(temp), [sys.executable, "-c", f"print({chr(10).join(lines)!r})"], "clang++")
            self.assertIn(said, out.getvalue())

    def unseen_race(self, pictures, stops):
        """warm() with a runner and a clock that are made up: a picture every 100 seconds, no line in the log before the end. Returns the seconds that passed."""
        clock = [0]

        class Part:
            returncode = None

            def __init__(self, command, stream):
                self.log, self.began = stream, clock[0]
                self.frames = command[command.index("--frames") + 1]
                self.folder = Path(command[command.index("--frames-dir") + 1]) if "--frames-dir" in command else None

            def poll(self):
                return self.returncode

            def wait(self, seconds=None):
                clock[0] += 1
                done, rest = divmod(clock[0] - self.began, 100)
                if self.folder and done <= pictures:
                    if not rest:
                        (self.folder / f"frame_{done * 20:06d}.ppm").write_text("")
                elif not (self.folder and stops):
                    self.log.write(b"[vu-live +0.0s] loaded 1 compiled vector programs from 1 files in vu\n" if self.folder is None else
                                   b"[vu-live +9.1s] 1 new vector programs compiled in 9.0 s (1 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\n")
                    self.log.write(f"[ee] stopped after {self.frames} frames, 5 cycles: frame limit reached\n".encode())
                    self.log.flush()
                    self.returncode = 0
                    return 0
                if clock[0] > 50000:
                    raise AssertionError("nobody ends it")
                raise subprocess.TimeoutExpired("runner", seconds)

        @contextlib.contextmanager
        def started(command, stdout, **options):
            yield Part(command, stdout)

        with tempfile.TemporaryDirectory() as temp, mock.patch.object(desktop.together, "started", started), \
                mock.patch.object(desktop.time, "monotonic", lambda: clock[0]), mock.patch.object(desktop, "ROUTES", {"prepare": 9000}), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                desktop.warm(Path(temp), ["runner"], "clang++")
            except subprocess.TimeoutExpired:
                return clock[0], "ended"
        return clock[0], "ready"

    def test_pictures_count_as_progress(self):
        seconds, how = self.unseen_race(73, False)  # a race of more than two hours
        self.assertEqual(how, "ready")
        self.assertGreater(seconds, 7300)
        seconds, how = self.unseen_race(50, True)  # it stands still after 5,000 seconds, and an hour later it is ended
        self.assertEqual(how, "ended")
        self.assertTrue(8600 <= seconds <= 8602, seconds)

    def test_a_line_in_the_log_counts_as_progress(self):
        talks = "import time\nfor n in range(6):\n print(n, flush=True)\n time.sleep(0.7)"  # four seconds, and never two of them without a line
        with tempfile.TemporaryDirectory() as temp, (Path(temp) / "log").open("wb") as log:
            desktop.watch([sys.executable, "-c", talks], None, log, timeout=3)
            self.assertEqual((Path(temp) / "log").read_bytes().split(), [b"0", b"1", b"2", b"3", b"4", b"5"])

    def test_an_unseen_run_that_never_ends_is_stopped(self):
        with tempfile.TemporaryDirectory() as temp, (Path(temp) / "log").open("wb") as log:
            start = time.monotonic()
            with self.assertRaises(subprocess.TimeoutExpired):
                desktop.watch([sys.executable, "-c", "import time; time.sleep(60)"], None, log, lambda: None, timeout=1)
            self.assertLess(time.monotonic() - start, 20)

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_the_package_takes_what_patches_add(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source, patch = Path(folder) / "native", Path(folder) / "new.patch"
            (source / "runtime").mkdir(parents=True)
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""), ("runtime/notes.txt", "")):
                (source / name).write_text(content)
            with self.assertRaisesRegex(RuntimeError, "runtime/b.h"):
                package.runtime_files(source, [])
            patch.write_text("--- /dev/null\n+++ b/runtime/b.h\n@@ -0,0 +1 @@\n+\n")
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source, [patch])]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/a.cpp", "runtime/b.h"])

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)


if __name__ == "__main__":
    unittest.main()
