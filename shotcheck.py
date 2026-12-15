"""Check a flat directory of storyboard images against a shot list."""
import argparse
import json
from pathlib import Path
from unicodedata import normalize


def is_appledouble(path):
    if not path.name.startswith("._"):
        return False
    # RFC 1740, Appendix B. Keep ordinary images with a ._ prefix.
    with path.open("rb") as stream:
        return stream.read(4) == bytes.fromhex("00051607")


def check(folder, expected):
    expected = [normalize("NFC", shot) for shot in expected]
    if not expected or len(set(expected)) != len(expected):
        raise ValueError("Shot list must be nonempty and contain unique IDs")
    files = {}
    empty = []
    for p in sorted(folder.iterdir()):
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            if is_appledouble(p):
                continue
            files.setdefault(normalize("NFC", p.stem), []).append(p.name)
            if not p.stat().st_size:
                empty.append(p.name)
    return dict(missing=sorted(set(expected)-files.keys()),
                unexpected=sorted(files.keys()-set(expected)),
                duplicates={k:v for k,v in files.items() if len(v)>1},
                empty=empty)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("shots", type=Path)
    args = parser.parse_args()
    try:
        lines = args.shots.read_text(encoding="utf-8-sig").splitlines()
        report = check(args.folder, [s.strip() for s in lines if s.strip()])
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(int(any(report.values())))
