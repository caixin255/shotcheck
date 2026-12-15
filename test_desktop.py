import tempfile
import unittest
from pathlib import Path

try:
    from desktop import command
except ModuleNotFoundError as error:
    if error.name not in {"tkinter", "_tkinter"}:
        raise
    command = None


@unittest.skipUnless(command, "Tk missing")
class DesktopTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        shots = folder / "镜号 list.txt"
        shots.write_text("01")
        self.output = folder / "report.html"
        self.inputs = (str(folder), str(shots), str(self.output))

    def test_options(self):
        args = command(*self.inputs, "1920 × 1080", "16：9", True, True)
        self.assertEqual(args[-8:], ["--size", "1920", "1080", "--ratio", "16", "9",
                                     "--grid", "--sequence"])

    def test_no_overwrite(self):
        self.output.touch()
        with self.assertRaises(ValueError):
            command(*self.inputs)

    def test_invalid_limits(self):
        for size in ("1:2", "0x4", "100x", "2x3x4"):
            with self.assertRaises(ValueError):
                command(*self.inputs, size)
