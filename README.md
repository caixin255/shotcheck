# Shotcheck · 分镜素材核对

[Desktop & CLI v0.1.0](https://github.com/caixin255/shotcheck/releases/tag/v0.1.0) · [Field note / 真实案例](CASE.md) · [Tests](https://github.com/caixin255/shotcheck/actions)

## Desktop · 桌面版

Download and extract the source archive. In the extracted directory, use Python 3.10+
with Tk and Pillow. The desktop interface and report are in Chinese.
解压源码后，在该目录运行以下命令。若缺少 Tk，请使用带 Tk 的 Python 发行版。

```sh
python3 -m pip install -r requirements.txt
python3 desktop.py
```

1. 选择图片目录、UTF-8 清单和新报告路径。Choose images, a UTF-8 shot list and a new HTML path.
2. 尺寸和比例可留空。Only enable grid review for equal 3×3 layouts.
3. 点击「开始质检」，结束后点击「打开报告」。Start the check, then open the report locally.

报告包含文件名，请在分享前复核。Reports include filenames. No media is uploaded.

## CLI · 命令行

Compare storyboard image filenames with a UTF-8 shot list. Runs locally with Python 3.9+ and no dependencies. Reads only the top level of the folder. No uploads. Source images are read-only.

每行写一个镜号，例如 27-04，对应 27-04.png。支持 PNG、JPG、JPEG 和 WebP。镜号区分大小写，扩展名忽略大小写。默认核对文件名和大小，并识别 macOS 元数据文件，不判断图片能否解码或画面是否正确。

```sh
python3 shotcheck.py ./images shots.txt
python3 -m unittest -v
```

JSON reports missing IDs, unexpected IDs, duplicate filenames sharing a stem, and empty files. Exit codes are 0 for clean, 1 for issues and 2 for invalid input.

输出依次列出缺失镜号、额外镜号、同镜号多文件及零字节文件。空清单或重复镜号会报错。

## Image checks · 图片质检

Use Python 3.10+ for the optional image tools. Keep the source files together.
The default filename check still works without Pillow.

```sh
python3 -m pip install -r requirements.txt
python3 shotcheck.py ./images shots.txt --sequence --inspect --html review.html
python3 shotcheck.py ./images shots.txt --size 1920 1080 --ratio 16 9
python3 shotcheck.py ./boards boards.txt --grid --html grid.html
```

- `--sequence` checks internal numeric suffix gaps per prefix in the list.
  清单中 A01、A04 会报告 ["A", 2, 3]。仅检查最长 12 位的数字尾号，不推断起止号。
- `--inspect` decodes the first frame, applies EXIF orientation and groups exact RGBA matches.
  检查首帧解码与像素完全相同的图片，不判断近似构图、色彩配置或剧情。
- `--size` and `--ratio` require exact matches. 尺寸和比例按显示方向严格核对。
- `--grid` flags uniform or transparent cells in an equal 3×3 layout, numbered 1–9 in reading order.
  仅适合等分九宫格。边框、文字可能遮盖空格，纯色镜头可能误报，需人工复查。
- `--html` creates a new standalone report. Existing files are never overwritten.
  报告含文件名，不嵌入图片。使用新的文件名保存。以上图片选项均自动启用解码检查。

## Cross-platform filenames · 跨平台文件名

Shot IDs use Unicode NFC for matching and duplicate detection. For example,
`Café` and `Cafe` followed by a combining acute accent count as one ID.
Names remain case-sensitive. Duplicate and empty file reports retain the original filenames.

镜号按 Unicode NFC 规范化后匹配。清单中出现等价镜号时，程序返回退出码 2。
从 Mac 拷贝素材后，只有以 `._` 开头且前四字节符合
[AppleDouble](https://www.rfc-editor.org/rfc/rfc1740.html) 标识的文件才会被跳过。
普通的 `._` 前缀图片仍参与检查。程序不会删除或重命名文件。

## License

[MIT](LICENSE) © 2026 caixin255
