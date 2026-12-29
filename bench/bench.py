#!/usr/bin/env python3
"""Time two or more ICMMon builds against each other in a real pseudo-terminal.

    python3 bench/bench.py go=/path/to/icmmon-go blood=./icmmon

Each build runs with the same arguments, screen size and files, and the order
flips every round. Needs Linux (it reads /proc) and Python 3, nothing else.
Prints one Markdown table per folder; every figure is a median unless its row
says otherwise.
"""
import fcntl
import os
import pty
import re
import select
import shutil
import signal
import statistics
import struct
import subprocess
import sys
import tempfile
import termios
import time

COLS, ROWS = 120, 36
ROUNDS = 5
ESC = re.compile(
    rb"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-9;?<>=$ ]*[@-~]|\x1b[()][A-Z0-9]|\x1b[=>78MPc]"
)
# Terminal questions a program may ask, and what a common terminal answers.
ANSWERS = [
    (b"\x1b[6n", b"\x1b[1;1R"),
    (b"\x1b]11;?", b"\x1b]11;rgb:0000/0000/0000\x1b\\"),
    (b"\x1b]10;?", b"\x1b]10;rgb:ffff/ffff/ffff\x1b\\"),
    (b"\x1b[c", b"\x1b[?62c"),
    (b"\x1b[?u", b"\x1b[?0u"),
]


class Tui:
    """One running program and everything it has drawn."""

    def __init__(self, binary, args):
        self.raw = b""
        go_r, go_w = os.pipe()
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.read(go_r, 1)  # wait until the window has its size
            env = {"PATH": "/usr/bin:/bin", "HOME": "/tmp", "TERM": "xterm-256color",
                   "COLORTERM": "truecolor", "LANG": "C.UTF-8"}
            os.execve(binary, ["icmmon"] + args, env)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
        self.started = time.perf_counter()
        os.write(go_w, b"x")
        os.close(go_r)
        os.close(go_w)

    def pump(self, timeout):
        if not select.select([self.fd], [], [], timeout)[0]:
            return
        try:
            data = os.read(self.fd, 1 << 16)
        except OSError:
            return
        for ask, answer in ANSWERS:
            for _ in range(data.count(ask)):
                os.write(self.fd, answer)
        self.raw += data

    def run_for(self, seconds):
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            self.pump(0.02)

    def until(self, text, timeout, start=0):
        """Milliseconds-precise time at which `text` was on screen, or None."""
        end = time.perf_counter() + timeout
        while time.perf_counter() < end:
            self.pump(0.02)
            if text in ESC.sub(b"", self.raw[start:]):
                return time.perf_counter()
        return None

    def cpu(self):
        f = open(f"/proc/{self.pid}/stat").read().rsplit(")", 1)[1].split()
        return (int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK")

    def rss_mb(self):
        return int(re.search(r"VmRSS:\s+(\d+)", open(f"/proc/{self.pid}/status").read())[1]) / 1024

    def close(self):
        try:
            os.write(self.fd, b"q")
        except OSError:
            pass
        for _ in range(150):
            self.pump(0.02)
            if os.waitpid(self.pid, os.WNOHANG)[0]:
                break
        else:
            os.kill(self.pid, signal.SIGKILL)
            os.waitpid(self.pid, 0)
        os.close(self.fd)


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


def make_tree(root, folders, per_folder):
    for i in range(folders):
        # Thousands of folders are nested a hundred to a parent.
        d = f"{root}/d{i:04d}" if folders <= 1000 else f"{root}/d{i // 100:04d}/s{i % 100:03d}"
        os.makedirs(d)
        for j in range(per_folder):
            write(f"{d}/f{j:03d}.txt", f"file {i} {j}\n" * 40)
    os.makedirs(f"{root}/d0000", exist_ok=True)
    write(f"{root}/d0000/f000.txt", "start\n")
    return root


def median(values):
    good = [v for v in values if v is not None]
    if not good:
        return "none"
    m = statistics.median(good)
    lost = len(values) - len(good)
    return (f"{m:.1f}" if m < 100 else f"{m:.0f}") + (f" ({lost} missed)" if lost else "")


def table(title, builds, rows):
    print(f"\n### {title}\n")
    print("| | " + " | ".join(builds) + " |")
    print("| --- |" + " ---: |" * len(builds))
    for name, got in rows:
        print(f"| {name} | " + " | ".join(median(got[b]) for b in builds) + " |")
    sys.stdout.flush()


def rounds(builds, n=ROUNDS):
    names = list(builds)
    for r in range(n):
        for b in names if r % 2 == 0 else names[::-1]:
            yield b


def bench_tree(builds, title, root):
    names = ["First paint, ms", "File write to screen, ms", "CPU per write, ms",
             "Keypress to screen, ms", "Memory at rest, MB", "Memory after 10 writes, MB",
             "CPU at rest, % of one core"]
    out = {n: {b: [] for b in builds} for n in names}
    target = f"{root}/d0000/f000.txt"
    for b in rounds(builds):
        write(target, "start\n")
        t = Tui(builds[b], ["--follow", root])
        seen = t.until(b"d0000/", 30)
        out[names[0]][b].append(seen and (seen - t.started) * 1e3)
        t.run_for(6)
        out[names[4]][b].append(t.rss_mb())
        a = t.cpu()
        t.run_for(10)
        out[names[6]][b].append((t.cpu() - a) * 10)
        a = t.cpu()
        for k in range(10):
            mark = "QZ"[k % 2] * 50
            at = len(t.raw)
            t0 = time.perf_counter()
            write(target, (mark + "\n") * 5)
            seen = t.until(mark.encode(), 5, at)
            out[names[1]][b].append(seen and (seen - t0) * 1e3)
            t.run_for(0.35)
        out[names[2]][b].append((t.cpu() - a) / 10 * 1e3)
        out[names[5]][b].append(t.rss_mb())
        for k in range(20):
            t.run_for(0.08)
            at = len(t.raw)
            t0 = time.perf_counter()
            os.write(t.fd, b"jk"[k % 2:k % 2 + 1])
            while len(t.raw) == at and time.perf_counter() - t0 < 2:
                t.pump(0.05)
            out[names[3]][b].append((time.perf_counter() - t0) * 1e3 if len(t.raw) > at else None)
        t.close()
    table(title, builds, out.items())


def bench_open(builds, title, root):
    got = {b: [] for b in builds}
    for b in rounds(builds, 3):
        t = Tui(builds[b], ["--no-session", root])
        seen = t.until(b"zebramark", 90)
        got[b].append(seen and (seen - t.started) * 1e3)
        t.close()
    table(title, builds, [("Start to rendered page, ms", got)])


def main():
    builds = dict(a.split("=", 1) for a in sys.argv[1:])
    if not builds:
        sys.exit(__doc__)
    builds = {b: os.path.abspath(p) for b, p in builds.items()}
    tmp = tempfile.mkdtemp(prefix="icmmon-bench-")
    try:
        ran = {b: [] for b in builds}
        for b in rounds(builds, 40):
            t0 = time.perf_counter()
            subprocess.run([builds[b], "--version"], stdout=subprocess.DEVNULL)
            ran[b].append((time.perf_counter() - t0) * 1e3)
        size = {b: [os.path.getsize(p) / 1e6] for b, p in builds.items()}
        table("Binary", builds, [("Size, MB", size), ("Run `--version` and exit, ms", ran)])
        bench_tree(builds, "100 files in 2 folders", make_tree(f"{tmp}/small", 2, 50))
        bench_tree(builds, "20,000 files in 400 folders", make_tree(f"{tmp}/files", 400, 50))
        bench_tree(builds, "20,000 files in 10,000 folders", make_tree(f"{tmp}/folders", 10_000, 2))
        os.makedirs(f"{tmp}/page")
        part = "## Part {0}\n\nSome *prose* with `code` and a [link](x.md).\n\n- one\n- two\n\n```python\nx = {0}\n```\n\n"
        body = "# Big\n\nzebramark\n\n"
        i = 0
        while len(body) < 1_000_000:
            body += part.format(i)
            i += 1
        write(f"{tmp}/page/AGENTS.md", body)
        bench_open(builds, "One 1 MB Markdown file", f"{tmp}/page")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
