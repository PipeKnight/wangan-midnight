#!/usr/bin/env python3
"""List the files on a memory card image, or compare the files of two cards: card.py CARD [CARD_B]"""
import struct
import sys
from pathlib import Path


def files(path):
    data = Path(path).read_bytes()
    page, cluster_pages, _ = struct.unpack_from("<HHH", data, 40)
    offset, _, root = struct.unpack_from("<III", data, 52)
    table = struct.unpack_from("<32I", data, 80)
    spare = page + (16 if len(data) == 16384 * 528 else 0)
    def cluster(number):
        first = number * cluster_pages
        return b"".join(data[(first + i) * spare:(first + i) * spare + page] for i in range(cluster_pages))
    size = page * cluster_pages
    def following(number):
        words = size // 4
        indirect = struct.unpack(f"<{words}I", cluster(table[number // words // words]))
        return struct.unpack(f"<{words}I", cluster(indirect[number // words % words]))[number % words]
    def chain(number):
        out = b""
        while number & 0x7fffffff != 0x7fffffff:
            number &= 0x7fffffff
            out += cluster(offset + number)
            number = following(number)
        return out
    found = {}
    def walk(number, count, prefix):
        entries = chain(number)
        for at in range(0, len(entries), 512):
            if count is not None and at // 512 >= count:
                break
            mode, _, length = struct.unpack_from("<HHI", entries, at)
            first = struct.unpack_from("<I", entries, at + 16)[0]
            name = entries[at + 64:at + 96].split(b"\0")[0].decode("ascii", "replace")
            if not mode & 0x8000 or name in (".", ".."):
                continue
            if mode & 0x20:
                walk(first, length, prefix + name + "/")
            else:
                found[prefix + name] = chain(first)[:length]
    walk(root, struct.unpack_from("<I", chain(root), 4)[0], "")
    return found


if __name__ == "__main__":
    cards = [files(path) for path in sys.argv[1:3]]
    for name in sorted(set().union(*cards)):
        contents = [card.get(name) for card in cards]
        line = f"{name}: " + ", ".join("missing" if c is None else f"{len(c)} bytes" for c in contents)
        if len(cards) == 2 and None not in contents:
            changed = [i for i, (a, b) in enumerate(zip(*contents)) if a != b]
            line += f", {len(changed)} bytes differ" + (f" from {changed[0]:#x} to {changed[-1]:#x}" if changed else "")
        print(line)
