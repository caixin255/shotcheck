import tempfile
import unittest
from pathlib import Path
from shotcheck import check

class TestCheck(unittest.TestCase):
    def test_issues(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            for name in ["01.PNG", "01.jpg", "03.webp", "notes.txt"]:
                (folder/name).write_bytes(b"x")
            (folder/"04.png").touch()
            self.assertEqual(check(folder, ["01","02","04"]), dict(
                missing=["02"], unexpected=["03"],
                duplicates={"01":["01.PNG","01.jpg"]}, empty=["04.png"]))

    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"27-04.jpeg").write_bytes(b"x")
            self.assertFalse(any(check(Path(d), ["27-04"]).values()))

    def test_invalid_list(self):
        for ids in [[], ["a","a"]]:
            with self.assertRaises(ValueError):
                check(Path("."), ids)
