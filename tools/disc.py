"""Identify a Wangan Midnight disc image and prepare a 2048-byte-sector copy and its boot program.

CD images can hold raw 2352-byte sectors. The runtime reads plain 2048-byte sectors, so a raw
image is converted once; a plain image is used where it is."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib

# Serial of each known edition -> video option for the runner.
EDITIONS = {"SLPS-20185": "--ntsc"}
PROGRAM = "85803eb5a14fff3647745f7ffb61120743bbd68d55c1390ff6d71c5962ed3e4f"  # its boot program, version 1.02, for the CD
# The game came on a CD. Copies that were turned into a DVD image have two words of the program's disc library changed: sceCdMmode always
# asks for a DVD, and sceCdGetDiskType always answers "a PlayStation 2 CD". (place in the file, the CD's word)
CD_WORDS = ((0x310D4, 0x0080802D), (0x31774, 0x0200102D))
BLOCK = 1024
FEW = 16  # so many blocks of the program may differ; in another version the code has moved, and nearly all of them do
# (stride, user data offset) in the order they are tried.
LAYOUTS = ((2048, 0), (2352, 24), (2352, 16), (2336, 8), (2448, 24))


class Disc:
    def __init__(self, path):
        self.file = Path(path).open("rb")
        self.size = Path(path).stat().st_size
        for self.stride, self.offset in LAYOUTS:
            if self.sector(16)[:6] == b"\x01CD001":
                break
        else:
            self.file.close()
            raise ValueError("This file is not a plain disc image. The game needs an .iso, or a .bin with raw CD sectors; images in other forms, such as .chd or .cso, have to be converted to .iso first")
        self.volume = self.sector(16)
        self.blocks = struct.unpack_from("<I", self.volume, 80)[0]
        lba, size = struct.unpack_from("<I4xI", self.volume, 156 + 2)
        self.files = {}
        self.walk(lba, size, "", 0)

    def sector(self, lba):
        self.file.seek(lba * self.stride + self.offset)
        return self.file.read(2048)

    def read(self, lba, size):
        data = b"".join(self.sector(lba + i) for i in range((size + 2047) // 2048))
        if len(data) < size:
            raise ValueError(f"Image truncated at sector {lba}")
        return data[:size]

    def walk(self, lba, size, prefix, depth):
        if depth > 8:
            raise ValueError("Directory loop")
        data = self.read(lba, size)
        for base in range(0, size, 2048):
            pos = base
            while pos < min(base + 2048, size) and data[pos]:
                length = data[pos]
                start, extent = struct.unpack_from("<I4xI", data, pos + 2)
                flags, n = data[pos + 25], data[pos + 32]
                name = data[pos + 33:pos + 33 + n]
                if name not in (b"\0", b"\1"):
                    text = prefix + name.decode("ascii", "replace").split(";")[0].upper()
                    if flags & 2:
                        self.walk(start, extent, text + "/", depth + 1)
                    else:
                        self.files[text] = (start, extent)
                pos += length

    def file_data(self, name):
        return self.read(*self.files[name])


def identify(disc):
    if "SYSTEM.CNF" not in disc.files:
        raise ValueError("No SYSTEM.CNF: not a PlayStation 2 game disc")
    cnf = disc.file_data("SYSTEM.CNF").decode("ascii", "replace")
    boot = re.search(r"^\s*BOOT2\s*=\s*cdrom0:\\?([^;\s]+)", cnf, re.M | re.I)
    if not boot:
        raise ValueError("SYSTEM.CNF has no BOOT2 program")
    program = boot[1].replace("\\", "/").upper()
    serial = re.fullmatch(r"([A-Z]{4})_(\d{3})\.(\d{2})", program)
    serial = "-".join((serial[1], serial[2] + serial[3])) if serial else None
    if serial not in EDITIONS:
        raise ValueError(f"Expected Wangan Midnight {', '.join(EDITIONS)}; found {serial or program}")
    elf = disc.file_data(program)
    if elf[:4] != b"\x7fELF":
        raise ValueError(f"{program} is not an ELF program")
    late = [name for name, (lba, size) in disc.files.items() if lba * 2048 + size > disc.size // disc.stride * 2048]
    if late:
        raise ValueError(f"The image ends before {len(late)} of its files; it is incomplete")
    fields = {k.upper(): v for k, v in re.findall(r"^\s*(\w+)\s*=\s*(\S+)", cnf, re.M)}
    return serial, program, elf, fields


def as_on_cd(elf):
    """The program with the disc library's two words as they are on the CD."""
    elf = bytearray(elf)
    for place, word in CD_WORDS:
        if len(elf) >= place + 4:
            struct.pack_into("<I", elf, place, word)
    return bytes(elf)


def quick_folder(elf):
    """Where the quick saves lie, below the player's folder. A quick save holds the places of the disc's files. They are others on the CD
    than on the DVD copies, and the game waits forever if they do not fit, so each kind has its own folder."""
    return "." if struct.pack("<I", 0x24100002) == elf[CD_WORDS[0][0]:CD_WORDS[0][0] + 4] else "CD"


def known(elf):
    """The list of code addresses belongs to one version of the program. The CD's program and the one of the DVD copies are that version,
    and so is one with a few small changes. Returns what is worth a line in the log, or None."""
    elf = as_on_cd(elf)
    if hashlib.sha256(elf).hexdigest() == PROGRAM:
        return None
    sums = base64.b64decode((Path(__file__).resolve().parent / "program.txt").read_text())
    sums = struct.unpack(f"<{len(sums) // 4}I", sums)
    blocks = [elf[i:i + BLOCK] for i in range(0, len(elf), BLOCK)]
    other = [i * BLOCK for i, block in enumerate(blocks) if i >= len(sums) or zlib.crc32(block) != sums[i]]
    if len(blocks) == len(sums) and len(other) <= FEW:
        return f"The program is version 1.02 with small changes near {', '.join(f'0x{place:X}' for place in other)}"
    raise ValueError(f"This is another version of the game: {len(other)} of {len(blocks)} parts of its program differ from version 1.02 of SLPS-20185")


def prepare(disc, game, path, image=None):
    """Write the boot program and the disc's description; convert raw sectors to IMAGE. Returns the image the runner reads."""
    serial, program, elf, fields = identify(disc)
    game.mkdir(parents=True, exist_ok=True)
    (game / program).write_bytes(elf)
    if disc.stride == 2048:
        image = path.resolve()
    else:
        image = image or game / "disc.iso"
        part = image.with_suffix(".part")
        with part.open("wb") as out:
            # A volume may count sectors behind its last file that a dump of the CD does not have.
            for lba in range(min(disc.blocks, disc.size // disc.stride)):
                data = disc.sector(lba)
                if len(data) != 2048:
                    raise ValueError(f"Image truncated at sector {lba} of {disc.blocks}")
                out.write(data)
        part.replace(image)
    info = {"serial": serial, "program": program, "video": EDITIONS[serial],
            "system_cnf": fields, "elf_sha256": hashlib.sha256(elf).hexdigest(), "elf_size": len(elf),
            "sector_layout": [disc.stride, disc.offset], "volume_sectors": disc.blocks,
            "image_sectors": disc.size / disc.stride, "files": len(disc.files), "image": str(image)}
    (game / "disc.json").write_text(json.dumps(info, indent=2) + "\n")
    (game / "files.txt").write_text("".join(
        f"{lba:8} {size:10} {name}\n" for name, (lba, size) in sorted(disc.files.items(), key=lambda f: f[1])))
    return info


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("game", type=Path, nargs="?", help="output directory; only identify when omitted")
    args = p.parse_args()
    try:
        disc = Disc(args.image)
        info = prepare(disc, args.game, args.image) if args.game else dict(zip(("serial", "program"), identify(disc)))
    except ValueError as error:
        raise SystemExit(f"Wangan Midnight: {error}")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
