#!/usr/bin/env python3
"""Redraw docs/demo.svg and docs/themes/*.svg from the real program.

    python3 _tools/shots.py [./icmmon]

Runs the binary in tmux on a copy of the sample workspace, plays a short
session the way an agent would, and draws what the terminal held as SVG.
Needs tmux and Python 3, nothing else.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
from html import escape

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = f"{HERE}/fixtures/sample-workspace"
COLS, ROWS = 120, 30
CW, CH, SIZE, PAD, BAR = 9, 20, 15, 16, 34
FG = "#d7dae0"
# Backgrounds as in src/tui/theme.blood; `default` keeps the terminal's own.
THEMES = {
    "default": "#0d1117", "neon": "#0b0220", "matrix": "#010801", "techno": "#05070f",
    "acid": "#07120d", "ultraviolet": "#120a1f", "redline": "#140606", "cream": "#f5eedc",
}

RESEARCH = """# Research notes

- [x] Collect sources
- [x] Summarise each one
- [x] Flag disagreements

| Source | Says | Confidence |
| --- | --- | --- |
| Paper A | Folders cut tokens | Medium |
| Blog B | Agents scale better | Low |
| Talk C | Stage contracts help review | High |
"""
DRAFT = """# Draft

Folder structure can replace **orchestration code** for sequential work.

## Why it works

- Each stage reads its `CONTEXT.md` contract
- Output lands in *output/* for the next stage
- A `check.md` says pass or fail before moving on
"""
MORE = DRAFT + """
## Where it stops

> Parallel work still wants more than one agent.

```python
for stage in sorted(workspace.stages):
    if stage.check != "pass":
        return stage  # the next one to work on
```
"""

SGR = re.compile(r"\x1b\[([0-9;:]*)m|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b.|(.)", re.S)
BASIC = ["#000000", "#cd3131", "#0dbc79", "#e5e510", "#2472c8", "#bc3fbc", "#11a8cd", "#e5e5e5",
         "#666666", "#f14c4c", "#23d18b", "#f5f543", "#3b8eea", "#d670d6", "#29b8db", "#ffffff"]
# Box characters are drawn as lines, so they join up like in a terminal.
BOX = {"─": "lr", "│": "ud", "┌": "rd", "┐": "ld", "└": "ru", "┘": "lu", "├": "udr", "┤": "udl",
       "┬": "lrd", "┴": "lru", "┼": "lrud", "╭": "rd", "╮": "ld", "╰": "ru", "╯": "lu"}


def colour(n):
    if n < 16:
        return BASIC[n]
    if n < 232:
        n -= 16
        step = [0, 95, 135, 175, 215, 255]
        return "#%02x%02x%02x" % (step[n // 36], step[n // 6 % 6], step[n % 6])
    return "#" + "%02x" % (8 + (n - 232) * 10) * 3


def cells(line):
    """(char, width, fg, bg, bold, italic, underline, faint) for each cell."""
    s = dict(fg=None, bg=None, b=False, i=False, u=False, f=False, v=False)
    clear = dict(s)
    out = []
    for m in SGR.finditer(line):
        if m[1] is not None:
            p = [int(x or 0) for x in re.split("[;:]", m[1])]
            k = 0
            while k < len(p):
                c = p[k]
                if c == 0: s = dict(clear)
                elif c == 1: s["b"] = True
                elif c == 2: s["f"] = True
                elif c == 3: s["i"] = True
                elif c == 4: s["u"] = True
                elif c == 7: s["v"] = True
                elif c == 22: s["b"] = s["f"] = False
                elif c == 23: s["i"] = False
                elif c == 24: s["u"] = False
                elif c == 27: s["v"] = False
                elif c in (38, 48):
                    if p[k + 1] == 2:
                        got, k = "#%02x%02x%02x" % tuple(p[k + 2:k + 5]), k + 4
                    else:
                        got, k = colour(p[k + 2]), k + 2
                    s["fg" if c == 38 else "bg"] = got
                elif c == 39: s["fg"] = None
                elif c == 49: s["bg"] = None
                elif 30 <= c <= 37: s["fg"] = BASIC[c - 30]
                elif 40 <= c <= 47: s["bg"] = BASIC[c - 40]
                elif 90 <= c <= 97: s["fg"] = BASIC[c - 82]
                elif 100 <= c <= 107: s["bg"] = BASIC[c - 92]
                k += 1
        elif m[2] and not unicodedata.combining(m[2]):
            wide = 2 if unicodedata.east_asian_width(m[2]) in "WF" else 1
            fg, bg = (s["bg"], s["fg"]) if s["v"] else (s["fg"], s["bg"])
            out.append((m[2], wide, fg, bg, s["b"], s["i"], s["u"], s["f"]))
    return out


def draw_row(line, page):
    """One terminal line as SVG, with its top at y = 0."""
    out, x, at = [], 0, []
    for c in cells(line):
        at.append((x, c))
        x += c[1]
    k = 0
    while k < len(at):
        j = k
        while j < len(at) and at[j][1][3] == at[k][1][3]:
            j += 1
        bg = at[k][1][3]
        if bg and bg != page:
            end = at[j - 1][0] + at[j - 1][1][1]
            out.append(f'<rect x="{at[k][0] * CW}" width="{(end - at[k][0]) * CW}" height="{CH}" fill="{bg}"/>')
        k = j
    k = 0
    while k < len(at):
        x, (ch, _, fg, _, bold, italic, under, faint) = at[k]
        fg = fg or (FG if page != THEMES["cream"] else "#1e1a15")
        if ch == " ":
            k += 1
            continue
        if ch in BOX:
            cx, cy, d = x * CW + CW / 2, CH / 2, ""
            for way in BOX[ch]:
                d += f"M{cx} {cy}" + {"l": f"H{x * CW}", "r": f"H{(x + 1) * CW}", "u": "V0", "d": f"V{CH}"}[way]
            out.append(f'<path d="{d}" stroke="{fg}"/>')
            k += 1
            continue
        style = at[k][1][2:3] + at[k][1][4:]
        j = k
        # A run ends at a style change, a box character or a wide gap.
        while j < len(at) and at[j][1][0] not in BOX and at[j][1][2:3] + at[j][1][4:] == style:
            if at[j][1][0] == " " and j + 1 < len(at) and at[j + 1][1][0] == " ":
                break
            # A symbol may come from another font, so it is placed alone.
            if j > k and (ord(at[j][1][0]) > 0x2000 or ord(at[j - 1][1][0]) > 0x2000):
                break
            j += 1
        end = j
        while at[j - 1][1][0] == " ":
            j -= 1
        text = "".join(c[0] for _, c in at[k:j])
        wide = at[j - 1][0] + at[j - 1][1][1] - x
        more = ' font-weight="700"' * bold + ' font-style="italic"' * italic
        more += ' text-decoration="underline"' * under + ' opacity=".6"' * faint
        fit = f' textLength="{wide * CW}" lengthAdjust="spacingAndGlyphs"' if len(text) > 1 else ""
        out.append(f'<text x="{x * CW}" y="{CH - 5}" fill="{fg}"{fit}{more}>{escape(text)}</text>')
        k = end
    return "".join(out)


def svg(frames, page, path):
    """Write frames, a list of (seconds, terminal lines), as one picture."""
    w, h = COLS * CW + 2 * PAD, ROWS * CH + PAD + BAR
    rows, uses, total = {}, [], sum(s for s, _ in frames)
    for _, lines in frames:
        body = ""
        for y, line in enumerate(lines[:ROWS]):
            drawn = draw_row(line, page)
            if drawn:
                name = rows.setdefault(drawn, f"r{len(rows)}")
                body += f'<use href="#{name}" y="{y * CH}"/>'
        uses.append(body)
    css, shown, start = "", "", 0.0
    for n, (secs, _) in enumerate(frames):
        if len(frames) > 1:
            a, b = 100 * start / total, 100 * (start + secs) / total
            before = f"0%{{visibility:hidden}}" if n else ""
            after = f"{b:.3f}%,100%{{visibility:hidden}}" if n < len(frames) - 1 else "100%{visibility:visible}"
            css += f"@keyframes f{n}{{{before}{a:.3f}%{{visibility:visible}}{after}}}"
            css += f"#f{n}{{visibility:hidden;animation:f{n} {total}s step-end infinite}}"
        shown += f'<g id="f{n}">{uses[n]}</g>'
        start += secs
    dots = "".join(f'<circle cx="{PAD + 6 + 20 * i}" cy="17" r="6" fill="{c}"/>'
                   for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]))
    defs = "".join(f'<g id="{name}">{drawn}</g>' for drawn, name in rows.items())
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                f'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,\'DejaVu Sans Mono\',monospace" '
                f'font-size="{SIZE}"><style>text{{white-space:pre}}{css}</style><defs>{defs}</defs>'
                f'<rect width="{w}" height="{h}" rx="10" fill="{page}" stroke="#8888" />{dots}'
                f'<g transform="translate({PAD} {BAR})">{shown}</g></svg>\n')
    print(f"{os.path.relpath(path, HERE)}  {os.path.getsize(path) // 1024} KB")


class Screen:
    def __init__(self, binary, theme, root, *flags):
        self.tmux = ["tmux", "-L", f"icmmon-shots-{os.getpid()}", "-f", "/dev/null"]
        self.run("new-session", "-d", "-x", str(COLS), "-y", str(ROWS), "env", "-u", "NO_COLOR",
                 "COLORTERM=truecolor", "TERM=tmux-256color", binary, "--theme", theme, *flags, root)
        time.sleep(1.5)

    def run(self, *args):
        return subprocess.run(self.tmux + list(args), check=True, capture_output=True, text=True).stdout

    def press(self, *keys):
        for k in keys:
            self.run("send-keys", k)
            time.sleep(0.2)

    def grab(self):
        time.sleep(0.6)
        return self.run("capture-pane", "-p", "-e", "-N").rstrip("\n").split("\n")

    def close(self):
        subprocess.run(self.tmux + ["kill-server"], capture_output=True)


def workspace(tmp, name):
    root = f"{tmp}/{name}/sample-workspace"
    shutil.copytree(SAMPLE, root)
    for rel in ("02_draft/output/draft.md", "02_draft/output/check.md"):
        os.remove(f"{root}/{rel}")
    old = time.time() - 3 * 3600
    for d, dirs, files in os.walk(root):
        for f in dirs + files:
            os.utime(f"{d}/{f}", (old, old))
    return root


def put(root, rel, text):
    with open(f"{root}/{rel}", "w") as f:
        f.write(text)


def demo(binary, tmp):
    root = workspace(tmp, "demo")
    s = Screen(binary, "neon", root, "--sort", "recent", "--hot", "30s")
    frames = []
    try:
        frames.append((1.8, s.grab()))
        s.press("f")
        frames.append((1.2, s.grab()))
        put(root, "01_research/output/research.md", RESEARCH)
        frames.append((1.8, s.grab()))
        s.press("d")
        frames.append((2.2, s.grab()))
        put(root, "02_draft/output/draft.md", DRAFT)
        frames.append((1.8, s.grab()))
        put(root, "02_draft/output/draft.md", MORE)
        frames.append((2.2, s.grab()))
        s.press("d")
        frames.append((2.6, s.grab()))
        put(root, "02_draft/output/check.md", "pass\n")
        frames.append((1.8, s.grab()))
        s.press("e")
        frames.append((2.4, s.grab()))
        s.press("o")
        frames.append((2.8, s.grab()))
        s.press("o", "e")
        time.sleep(18)
        frames.append((2.0, s.grab()))
    finally:
        s.close()
    svg(frames, THEMES["neon"], f"{HERE}/docs/demo.svg")


def themes(binary, tmp):
    os.makedirs(f"{HERE}/docs/themes", exist_ok=True)
    for name, page in THEMES.items():
        root = workspace(tmp, name)
        s = Screen(binary, name, root, "--follow")
        try:
            put(root, "01_research/output/research.md", RESEARCH)
            time.sleep(1)
            put(root, "02_draft/output/draft.md", MORE)
            svg([(1, s.grab())], page, f"{HERE}/docs/themes/{name}.svg")
        finally:
            s.close()


def main():
    binary = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else f"{HERE}/icmmon")
    tmp = tempfile.mkdtemp(prefix="icmmon-shots-")
    try:
        demo(binary, tmp)
        themes(binary, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
