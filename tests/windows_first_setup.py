"""Windows only: the first setup with the finished EXE as a browser saves it. windows_first_setup.py EXE DATA; loads the real build tools into DATA.

Windows marks such a file. In other ports of mine .NET then refused to load the EXE's own check of the tools, and the first setup stopped there. This
port has no such step, and this keeps it so. The disc is a made-up one with the right name: the setup installs the tools and starts its Python, which
finds that the program on the disc is not the game. No game data."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "tools")]
from test_tools import sectors  # noqa: E402


def main():
    exe, data = map(Path, sys.argv[1:])
    with tempfile.TemporaryDirectory(prefix="wm marked ", ignore_cleanup_errors=True) as folder:
        folder = Path(folder)
        marked = folder / exe.name
        shutil.copyfile(exe, marked)
        with open(f"{marked}:Zone.Identifier", "w") as mark:
            mark.write("[ZoneTransfer]\nZoneId=3\n")
        (folder / "disc.iso").write_bytes(b"".join(sectors()))
        done = subprocess.run([marked, "--prepare", "--disc", folder / "disc.iso", "--data-dir", data], stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    print(done.stdout)
    missing = [name for name in ("llvm-mingw/bin/clang++.exe", "ninja/ninja.exe", "python/python.exe") if not (data / "cache/portable" / name).is_file()]
    if missing or not done.returncode or "This is another version of the game" not in done.stdout:
        sys.exit(f"The setup did not get as far as the disc's program: exit {done.returncode}, missing {missing}")
    print("A marked EXE installs the build tools and starts the setup")


if __name__ == "__main__":
    main()
