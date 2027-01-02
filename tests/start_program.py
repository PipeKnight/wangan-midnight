"""The Windows start program for tests: built as tools/package.py builds it, with the windows of packaging/kit and a made-up disc. No game data."""
import os
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from package import KIT  # noqa: E402


def csc():
    return os.environ.get("CSC") or str(Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe")


def build(output, support, *, changes=()):
    """changes: texts to replace in Launcher.cs."""
    source = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
    for old, new in (("@NUMBER@", "1.0.0"), ("@VERSION@", "1.0.0-test"), *changes):
        if old not in source:
            raise SystemExit(f"Not in Launcher.cs: {old}")
        source = source.replace(old, new)
    main = output.with_name(output.stem + "-Launcher.cs")
    main.write_text(source, encoding="utf-8")
    subprocess.run([csc(), "/nologo", "/platform:x64", "/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", "/r:System.IO.Compression.dll",
                    "/r:System.IO.Compression.FileSystem.dll", f"/resource:{support},Support", f"/out:{output}", str(main),
                    *(str(ROOT / "packaging/kit" / name) for name in KIT)], check=True)


def image(program="SLPS_201.85"):
    """The smallest disc that a PlayStation 2 would start. From my Battle Gear 3 port."""
    def record(name, sector, size):
        data = bytearray(33 + len(name) + (1 - len(name) % 2))
        data[0], data[32] = len(data), len(name)
        struct.pack_into("<I4xI", data, 2, sector, size)
        data[33:33 + len(name)] = name.encode()
        return data
    elf, config = b"\x7fELF" + bytes(60), f"BOOT2 = cdrom0:\\{program};1\r\nVER = 1.00\r\nVMODE = NTSC\r\n".encode()
    data = bytearray(24 * 2048)
    data[16 * 2048:16 * 2048 + 6] = b"\x01CD001"
    struct.pack_into("<I", data, 16 * 2048 + 80, 24)
    struct.pack_into("<I4xI", data, 16 * 2048 + 158, 20, 2048)
    for sector, part in ((20, record("SYSTEM.CNF;1", 21, len(config)) + record(program + ";1", 22, len(elf))), (21, config), (22, elf)):
        data[sector * 2048:sector * 2048 + len(part)] = part
    return bytes(data)
