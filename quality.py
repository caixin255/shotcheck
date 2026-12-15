"""Optional image inspection and standalone local reports."""
import hashlib
import re
import warnings
from html import escape


def sequence(ids):
    groups = {}
    for shot in ids:
        match = re.fullmatch(r"(.*?)([0-9]{1,12})", shot)
        if match:
            groups.setdefault(match[1], set()).add(int(match[2]))
    gaps = []
    for prefix, numbers in groups.items():
        ordered = sorted(numbers)
        for a, b in zip(ordered, ordered[1:]):
            if b > a + 1:
                gaps.append([prefix, a + 1, b - 1])
    return gaps


def inspect(paths, size=None, ratio=None, grid=False):
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise ValueError("Install Pillow to use image checks")
    rows, hashes = [], {}
    issues = dict(unreadable=[], wrong_size=[], wrong_ratio=[], grid_review=[])
    for path in paths:
        name = path.name
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(path, formats=["PNG", "JPEG", "WEBP"]) as im:
                    im.verify()
                with Image.open(path, formats=["PNG", "JPEG", "WEBP"]) as im:
                    image = ImageOps.exif_transpose(im).convert("RGBA")
            w, h = image.size
            digest = hashlib.sha256(image.tobytes()).digest()
            hashes.setdefault((w, h, digest), []).append(name)
            rows.append((name, f"{w} × {h}"))
            if size and (w, h) != size:
                issues["wrong_size"].append(name)
            if ratio and w * ratio[1] != h * ratio[0]:
                issues["wrong_ratio"].append(name)
            if grid:
                cells = []
                for i in range(9):
                    x, y = i % 3, i // 3
                    tile = image.crop((x*w//3, y*h//3, (x+1)*w//3, (y+1)*h//3))
                    if (not tile.width or not tile.height or
                            tile.getchannel("A").getbbox() is None or
                            all(lo == hi for lo, hi in tile.getextrema())):
                        cells.append(i + 1)
                if cells:
                    issues["grid_review"].append([name, cells])
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError,
                Image.DecompressionBombWarning) as exc:
            issues["unreadable"].append([name, type(exc).__name__])
            rows.append((name, "无法读取"))
    issues["same_pixels"] = [names for names in hashes.values() if len(names) > 1]
    for key, enabled in (("wrong_size", size), ("wrong_ratio", ratio), ("grid_review", grid)):
        if not enabled:
            del issues[key]
    return issues, rows


LABELS = dict(missing="缺失镜号", unexpected="清单外镜号", duplicates="同名文件",
              empty="空文件", unreadable="无法读取", wrong_size="尺寸不符",
              wrong_ratio="比例不符", grid_review="疑似空格", same_pixels="像素相同",
              gaps="清单断号")


def render(report, rows):
    parts = ['''<!doctype html><html lang="zh"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shotcheck · 分镜质检</title><style>
body{max-width:900px;margin:5vh auto;padding:0 5%;background:#101923;color:#e9f1fa;
font:16px/1.65 system-ui;overflow-wrap:anywhere}header{color:#75dece;letter-spacing:3px}
h1{font-size:clamp(26px,5vw,44px);margin:12px 0}section{padding:16px 22px;
background:#1c2b3a;border-radius:12px;margin:14px 0}summary{cursor:pointer}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:10px 0;
border-bottom:1px solid #334354}td:last-child{text-align:right;white-space:nowrap}
small,th{color:#acc2d6}b{color:#ffbe83}</style><header>SHOTCHECK / QC</header>''']
    count = sum(bool(v) for v in report.values())
    parts.append(f"<h1>{len(rows)} 张图片 · {count} 类待复核</h1>")
    parts.append("<small>仅列出启用的检查。九宫格按从左到右、从上到下编号 1–9，纯色格需人工确认。</small>")
    if "wrong_size" not in report and "wrong_ratio" not in report:
        parts.append("<p>未指定尺寸和比例标准，像素尺寸仅供参考。</p>")
    for key, values in report.items():
        entries = list(values.items()) if isinstance(values, dict) else values
        parts.append(f"<section><details {'open' if values else ''}><summary>"
                     f"{LABELS[key]} · {escape(key)}　<b>{len(values)}</b></summary>")
        for item in entries:
            parts.append(f"<div>{escape(str(item))}</div>")
        parts.append("</details></section>")
    parts.append("<table><tr><th>文件名</th><th>像素尺寸</th></tr>")
    for name, size in rows:
        parts.append(f"<tr><td>{escape(name)}</td><td>{escape(size)}</td></tr>")
    return "".join(parts) + "</table></html>"
