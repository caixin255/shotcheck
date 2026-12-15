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


class TestPortableNames(unittest.TestCase):
    def test_canonical_equivalence(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder/"Cafe\u0301.png").write_bytes(b"x")
            self.assertFalse(any(check(folder, ["Café"]).values()))

    def test_equivalent_ids_are_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                check(Path(d), ["Café", "Cafe\u0301"])

    def test_metadata_and_real_dot_files(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder/"01.png").write_bytes(b"x")
            (folder/"._01.png").write_bytes(b"\x00\x05\x16\x07" + bytes(30))
            (folder/"._02.png").write_bytes(b"x")
            self.assertFalse(any(check(folder, ["01", "._02"]).values()))
