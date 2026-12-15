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


def check(folder, expected, paths=None):
    expected = [normalize("NFC", shot) for shot in expected]
    if not expected or len(set(expected)) != len(expected):
        raise ValueError("Shot list must be nonempty and contain unique IDs")
    files = {}
    empty = []
    for p in sorted(folder.iterdir()):
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            if is_appledouble(p):
                continue
            if paths is not None:
                paths.append(p)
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
    parser.add_argument("--inspect", action="store_true", help="Decode and compare pixels")
    parser.add_argument("--grid", action="store_true", help="Flag uniform 3x3 cells")
    parser.add_argument("--sequence", action="store_true", help="Find gaps in shot list")
    parser.add_argument("--size", nargs=2, type=int, metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--ratio", nargs=2, type=int, metavar=("W", "H"))
    parser.add_argument("--html", type=Path, help="Write a new HTML report")
    args = parser.parse_args()
    try:
        lines = args.shots.read_text(encoding="utf-8-sig").splitlines()
        ids = [normalize("NFC", s.strip()) for s in lines if s.strip()]
        paths = []
        report = check(args.folder, ids, paths)
        if args.sequence or args.inspect or args.grid or args.size or args.ratio or args.html:
            from quality import inspect, render, sequence
            if args.sequence:
                report["gaps"] = sequence(ids)
            if args.inspect or args.grid or args.size or args.ratio or args.html:
                if any(n <= 0 for n in (args.size or []) + (args.ratio or [])):
                    parser.error("Dimensions must be positive")
                issues, rows = inspect(paths, tuple(args.size or []), args.ratio, args.grid)
                report.update(issues)
                if args.html:
                    if args.html.suffix.lower() != ".html":
                        parser.error("Use a new .html path")
                    with args.html.open("x", encoding="utf-8") as output:
                        output.write(render(report, rows))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(int(any(report.values())))
