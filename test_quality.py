import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from quality import inspect, render, sequence

try:
    from PIL import Image
except ImportError:
    Image = None


class TestReport(unittest.TestCase):
    def test_sequence(self):
        self.assertEqual(sequence(["A04", "A01", "B02"]), [["A", 2, 3]])

    def test_escape(self):
        self.assertNotIn("<script>", render({"missing": ["<script>"]}, []))


@unittest.skipUnless(Image, "Install Pillow")
class TestImages(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.file = self.root / "01.png"
        self.image = Image.new("RGB", (90, 90))
        for i in range(1, 9):
            self.image.putpixel((30*(i % 3), 30*(i // 3)), (255, 255, 255))
        self.image.save(self.file)

    def test_grid(self):
        self.assertEqual(inspect([self.file], grid=True)[0]["grid_review"], [["01.png", [1]]])

    def test_dimensions(self):
        issues, _ = inspect([self.file], (90, 90), (16, 9))
        self.assertEqual(issues["wrong_ratio"], ["01.png"])
        self.assertFalse(issues["wrong_size"])
        self.assertNotIn("wrong_size", inspect([self.file])[0])

    def test_decode_and_duplicates(self):
        copy = self.root / "02.png"
        self.image.save(copy, compress_level=0)
        bad = self.root / "03.png"
        bad.write_bytes(self.file.read_bytes()[:40])
        issues, _ = inspect([bad, self.file, copy])
        self.assertEqual(issues["same_pixels"], [["01.png", "02.png"]])
        self.assertEqual(issues["unreadable"][0][0], "03.png")

    def test_cli(self):
        shots = self.root / "shots.txt"
        shots.write_text("01")
        out = self.root / "test.html"
        cmd = [sys.executable, "shotcheck.py", str(self.root), str(shots), "--html", str(out)]
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        out.write_text("keep")
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
        self.assertEqual(out.read_text(), "keep")
        self.assertEqual(subprocess.run(cmd[:-2]+["--grid"], capture_output=True).returncode, 1)
