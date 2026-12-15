"""Shotcheck desktop launcher. Requires Tk and Pillow for image reports."""
import json
import re
import subprocess
import sys
import tkinter as tk
import webbrowser
from pathlib import Path
from queue import Queue
from threading import Thread
from tkinter import filedialog, ttk

from quality import LABELS


def command(folder, shots, target, size="", ratio="", grid=False, sequence=False):
    if not folder or not Path(folder).is_dir() or not Path(shots).is_file():
        raise ValueError("请选择图片目录和 UTF-8 镜号清单")
    output = Path(target)
    if output.suffix.lower() != ".html" or output.exists():
        raise ValueError("请指定一个尚不存在的 .html 文件")
    args = [sys.executable, "-X", "utf8", str(Path(__file__).with_name("shotcheck.py")),
            str(Path(folder).resolve()), str(Path(shots).resolve()), "--html", str(output.absolute())]
    for flag, value, separator in [("--size", size, "[xX×]"), ("--ratio", ratio, "[:：]")]:
        if value.strip():
            pair = re.split(separator, value.strip())
            if len(pair) != 2 or any(not re.fullmatch(r"[1-9][0-9]*", n.strip()) for n in pair):
                raise ValueError("请使用 1920x1080 或 16:9 格式")
            args.extend([flag, *(n.strip() for n in pair)])
    if grid:
        args.append("--grid")
    if sequence:
        args.append("--sequence")
    return args


def execute(args):
    result = subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode not in (0, 1) or not result.stdout:
        raise ValueError(result.stderr.strip().splitlines()[-1] if result.stderr else "检查中断")
    report = json.loads(result.stdout)
    return "  ·  ".join(f"{LABELS[key]} {len(v)}" for key, v in report.items() if v) or "已启用的检查未发现异常"


class App:
    def __init__(self, root):
        self.root = root
        root.title("Shotcheck   /   分镜质检")
        root.minsize(630, 455)
        panel = ttk.Frame(root, padding=24)
        panel.pack(fill="both", expand=True)
        panel.columnconfigure(1, weight=1)
        ttk.Label(panel, text="Shotcheck   /   分镜质检", font=("Helvetica", 23, "bold")).grid(
            row=0, columnspan=3, sticky="w")
        ttk.Label(panel, text="仅在本机读取图片   ·   清单每行一个镜号，不含扩展名").grid(
            row=1, columnspan=3, sticky="w", pady=(4, 18))
        self.fields = [tk.StringVar(root) for _ in range(5)]
        for i, label in enumerate(["图片目录", "镜号清单", "保存报告", "尺寸  1920×1080", "比例  16:9"]):
            ttk.Label(panel, text=label).grid(row=i+2, column=0, sticky="w", padx=(0, 12))
            ttk.Entry(panel, textvariable=self.fields[i], width=34).grid(
                row=i+2, column=1, sticky="ew", pady=5)
            if i < 3:
                ttk.Button(panel, text="选择…", command=lambda n=i: self.pick(n)).grid(
                    row=i+2, column=2, padx=(10, 0))
            else:
                ttk.Label(panel, text="选填").grid(row=i+2, column=2)
        self.grid = tk.BooleanVar(root)
        self.sequence = tk.BooleanVar(root)
        options = ttk.Frame(panel)
        options.grid(row=7, columnspan=3, sticky="w", pady=12)
        for label, var in [("九宫格空白初筛", self.grid), ("清单断号检查", self.sequence)]:
            ttk.Checkbutton(options, text=label, variable=var).pack(side="left", padx=(0, 18))
        self.status = tk.StringVar(root, "自动检查图片解码、同像素图片与清单差异。")
        ttk.Label(panel, textvariable=self.status, wraplength=540).grid(
            row=8, columnspan=3, sticky="w", pady=10)
        self.run = ttk.Button(panel, text="开始质检", command=self.start)
        self.run.grid(row=9, column=0, sticky="w")
        self.view = ttk.Button(panel, text="打开报告", state="disabled",
                               command=lambda: webbrowser.open(self.report.as_uri()))
        self.view.grid(row=9, column=2)
        self.results = Queue()

    def pick(self, n):
        dialogs = [filedialog.askdirectory, filedialog.askopenfilename,
                   lambda: filedialog.asksaveasfilename(defaultextension=".html",
                                                        initialfile="shotcheck.html")]
        value = dialogs[n]()
        if value:
            self.fields[n].set(value)

    def start(self):
        values = [v.get() for v in self.fields]
        self.view.configure(state="disabled")
        try:
            args = command(*values, self.grid.get(), self.sequence.get())
        except (ValueError, OSError) as error:
            self.status.set(str(error))
            return
        self.report = Path(values[2]).absolute()
        self.run.configure(state="disabled")
        self.status.set("正在检查，请稍候…")

        def worker():
            try:
                self.results.put((True, execute(args)))
            except (ValueError, OSError) as error:
                self.results.put((False, str(error)))

        Thread(target=worker, daemon=True).start()
        self.root.after(100, self.poll)

    def poll(self):
        if self.results.empty():
            self.root.after(100, self.poll)
            return
        ok, message = self.results.get()
        self.status.set(message)
        self.run.configure(state="normal")
        if ok:
            self.view.configure(state="normal")


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
