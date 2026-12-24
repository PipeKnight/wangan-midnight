from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import perf
from run import pad_options


class Measure(unittest.TestCase):
    def test_figures(self):
        rows = [[str(100 + i), "10.00", "20.00", "0", "0", "5", "0", "0"] for i in range(199)] + [["299", "50.00", "60.00", "0", "0", "5", "0", "0"]]
        got = perf.measure(rows)
        self.assertEqual((got["frames"], got["average_fps"], got["one_percent_low_fps"]), (200, 98.0, 33.3))
        self.assertEqual((got["worst_ms"], got["worst_frame"], got["frames_over_budget"], got["median_cpu_ms"]), (50.0, 299, 1, 20.0))


class LateShaders(unittest.TestCase):
    def test_only_after_the_state(self):
        early = "[gpu] 9 shaders compiled in 38 ms\n[gpu] prepared 2x programs\n[state] loaded frame 5\n[ee] stopped\n"
        self.assertEqual(perf.late_shaders(early), [])
        self.assertEqual(perf.late_shaders(early + "[gpu] prepared 3x programs\n"), ["[gpu] prepared 3x programs"])


class PadOptions(unittest.TestCase):
    def test_cut_to_a_range(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pad.txt"
            path.write_text("10 16384 100\n20 0 128\n30 49152 90\n")
            self.assertEqual(pad_options(path), ["--press", "10:cross:10", "--axis", "10:lx:100:10", "--axis", "20:lx:128:10",
                                                 "--press", "30:cross+square:1", "--axis", "30:lx:90:1"])
            self.assertEqual(pad_options(path, 15, 22), ["--press", "15:cross:5", "--axis", "15:lx:100:5", "--axis", "20:lx:128:3"])


if __name__ == "__main__":
    unittest.main()
