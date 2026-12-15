# Shotcheck · 分镜素材核对

Compare storyboard image filenames with a UTF-8 shot list. Runs locally with Python 3.9+ and no dependencies. Reads only the top level of the folder. No uploads or file changes.

每行写一个镜号，例如 27-04，对应 27-04.png。支持 PNG、JPG、JPEG 和 WebP。镜号区分大小写，扩展名忽略大小写。仅检查文件名和大小，不判断图片能否解码或画面是否正确。

```sh
python3 shotcheck.py ./images shots.txt
python3 -m unittest -v
```

JSON reports missing IDs, unexpected IDs, duplicate filenames sharing a stem, and empty files. Exit codes are 0 for clean, 1 for issues and 2 for invalid input.

输出依次列出缺失镜号、额外镜号、同镜号多文件及零字节文件。空清单或重复镜号会报错。

## License

[MIT](LICENSE) © 2026 caixin255
