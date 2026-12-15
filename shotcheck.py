"""Check a flat directory of storyboard images against a shot list."""
import argparse
import json
from pathlib import Path

def check(folder, expected):
    if not expected or len(set(expected)) != len(expected):
        raise ValueError("Shot list must be nonempty and contain unique IDs")
    files = {}
    empty = []
    for p in sorted(folder.iterdir()):
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            files.setdefault(p.stem, []).append(p.name)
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
