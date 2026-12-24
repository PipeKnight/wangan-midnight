import io
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import inspect_disc as disc


def elf(entry=0x100000, size=64):
    head = b"\x7fELF\x01\x01\x01" + bytes(9) + struct.pack("<HHIIIIIHHHHHH", 2, 8, 1, entry, 52, 0, 0, 52, 32, 1, 0, 0, 0)
    return head + struct.pack("<8I", 1, 84, 0x100000, 0x100000, size, size, 5, 16) + bytes(size)


class FakeImage:
    def __init__(self, files, cut=0):
        self.layers = [type("Layer", (), {"sectors": 1000})()]
        self.entries, body = [], bytearray()
        for name, data in files.items():
            sector = len(body) // 2048
            self.entries.append((name, None, sector, len(data)))
            body += data + bytes(-len(data) % 2048)
        body = body[:len(body) - cut]
        self.file, self.size = io.BytesIO(body), len(body)

    def files(self):
        return iter(self.entries)


CNF = b"BOOT2 = cdrom0:\\SLPS_201.85;1\r\nVER = 1.00\r\nVMODE = NTSC\r\n"


class Recognition(unittest.TestCase):
    def test_accepts_other_layouts_without_a_hash_list(self):
        identity, _ = disc.inspect(FakeImage({"DATA.BIN": b"x" * 5000, "SLPS_201.85": elf(), "SYSTEM.CNF": CNF}))
        self.assertEqual((identity["serial"], identity["video"], identity["version"]), ("SLPS-20185", "NTSC", "1.00"))

    def test_rejects_tokyo_xtreme_racer_zero(self):
        with self.assertRaisesRegex(ValueError, "SLUS_201.89"):
            disc.inspect(FakeImage({"SYSTEM.CNF": CNF.replace(b"SLPS_201.85", b"SLUS_201.89"), "SLUS_201.89": elf()}))

    def test_rejects_truncated_image(self):
        with self.assertRaisesRegex(ValueError, "ends before 1 file"):
            disc.inspect(FakeImage({"SYSTEM.CNF": CNF, "SLPS_201.85": elf(), "DATA.BIN": b"x" * 9000}, cut=4096))

    def test_rejects_bad_programs(self):
        for data in (b"not an elf" * 10, elf(entry=0x200000), elf()[:100]):
            with self.assertRaises(ValueError):
                disc.check_elf(data)


if __name__ == "__main__":
    unittest.main()
