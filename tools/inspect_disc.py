"""Identify a Wangan Midnight (PS2, 2002) image by its contents and check that it is complete.

Usage: python3 -I tools/inspect_disc.py IMAGE.iso [--backend local/backend] [--files]
Prints one JSON object. The exit status is 2 for an unrelated, damaged or truncated image.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

SERIAL = "SLPS-20185"
PROGRAM = "SLPS_201.85"
SECTOR = 2048


def boot_config(data):
    fields = {}
    for line in data.decode("ascii", "replace").lstrip("\ufeff").splitlines():
        key, separator, value = line.partition("=")
        if separator:
            fields.setdefault(key.strip().upper(), []).append(value.strip())
    boots = fields.get("BOOT2", [])
    if len(boots) != 1:
        raise ValueError("SYSTEM.CNF must name one BOOT2 program")
    match = re.fullmatch(r"cdrom0?:[\\/]*([^\\/;]+)(?:;1)?", boots[0], re.I)
    if not match:
        raise ValueError(f"Unsupported BOOT2 value: {boots[0]!r}")
    return match[1].upper(), fields.get("VER", ["unknown"])[0], fields.get("VMODE", ["NTSC"])[0].upper()


def check_elf(elf):
    if len(elf) < 52 or elf[:7] != b"\x7fELF\x01\x01\x01" or struct.unpack_from("<HH", elf, 16) != (2, 8):
        raise ValueError("The boot program is not a little-endian MIPS executable")
    entry, start = struct.unpack_from("<II", elf, 24)
    count = struct.unpack_from("<H", elf, 44)[0]
    runnable = False
    for i in range(count):
        at = start + i * 32
        if at + 32 > len(elf):
            raise ValueError("Truncated ELF program header")
        kind, offset, base, _, size, memory, flags = struct.unpack_from("<7I", elf, at)
        if kind != 1:
            continue
        if offset + size > len(elf) or size > memory or base + memory > 32 << 20:
            raise ValueError("Invalid EE load segment")
        runnable |= bool(flags & 1) and base <= entry < base + size
    if not runnable:
        raise ValueError("The EE entry point is outside executable code")
    return entry


def inspect(image):
    """Return (identity, elf). Every file must lie inside the image; dummy files are reported, not rejected."""
    entries = list(image.files())
    names = [e[0].upper() for e in entries]
    if len(set(names)) != len(names):
        raise ValueError("Ambiguous disc entries")
    files = dict(zip(names, entries))
    if "SYSTEM.CNF" not in files:
        raise ValueError("Missing SYSTEM.CNF")

    def read(entry, limit=32 << 20):
        path, _, sector, size = entry
        if not 0 < size <= limit:
            raise ValueError(f"{path} has an unexpected length")
        image.file.seek(sector * SECTOR)
        data = image.file.read(size)
        if len(data) != size:
            raise ValueError(f"{path} is truncated")
        return data

    program, version, video = boot_config(read(files["SYSTEM.CNF"], 4096))
    if program != PROGRAM:
        raise ValueError(f"Expected {PROGRAM}, the disc boots {program}")
    if program not in files:
        raise ValueError(f"Missing {program}")
    late = [p for p, _, sector, size in entries if sector * SECTOR + size > image.size]
    if late:
        raise ValueError(f"The image ends before {len(late)} file(s), first: {late[0]}")
    declared = image.layers[0].sectors * SECTOR
    elf = read(files[program])
    entry = check_elf(elf)
    return {
        "serial": SERIAL, "program": program, "version": version, "video": video,
        "elf_bytes": len(elf), "elf_sha256": hashlib.sha256(elf).hexdigest(), "entry": f"0x{entry:08x}",
        "image_bytes": image.size, "volume_bytes": declared, "image_covers_volume": image.size >= declared,
        "layers": len(image.layers), "files": len(entries), "file_bytes": sum(e[3] for e in entries),
        "empty_files": [e[0] for e in entries if not e[3]],
        "irx": sorted(n for n in names if n.endswith(".IRX")),
        "other_programs": sorted(n for n in names if n != program and re.search(r"(^|/)[A-Z]{4}_\d{3}\.\d\d$|\.ELF$", n)),
    }, elf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--backend", type=Path, default=Path(__file__).resolve().parents[1] / "local/backend")
    parser.add_argument("--files", action="store_true", help="also list every file with its sector and size")
    args = parser.parse_args()
    sys.path.insert(0, str(args.backend.resolve() / "scripts"))
    from disc import Image
    try:
        image = Image(args.image)
        with image.file:
            identity, _ = inspect(image)
            if args.files:
                identity["listing"] = [[e[0], e[2], e[3]] for e in image.files()]
        print(json.dumps(identity, indent=1))
    except (OSError, ValueError, struct.error) as error:
        parser.exit(2, f"Disc check failed: {error}\n")


if __name__ == "__main__":
    main()
