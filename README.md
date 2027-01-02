<div align="center">

# 🩸 ICMMon-BLOOD

**Watch your AI agent work, one file at a time. Now with 3 ms startup.**

A live terminal monitor for [ICM](#what-icm-is) workspaces: a folder tree on the left, the file your agent is writing on the right, rendered Markdown, diffs as they land, and a summary of where each stage stands. It is [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) rebuilt in [Blood](https://blood-lang.org), and it is fast.

**Built for [Interpretable Context Methodology (ICM)](https://github.com/RinDig/Interpretable-Context-Methodology) by Van Clief and McDermott, and its [icm-architect](https://github.com/RinDig/icm-architect) skill.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Blood 0.0.30](https://img.shields.io/badge/blood-0.0.30-b3001b)
![Linux x86-64](https://img.shields.io/badge/platform-linux%20x86--64-informational)
![Binary 2.2 MB](https://img.shields.io/badge/binary-2.2%20MB-39ff88)
![115 tests](https://img.shields.io/badge/tests-115-39ff88)

![ICMMon following an agent through a three-stage workspace: follow, diff, rendered draft, edit list and stage summary](docs/demo.svg)

</div>

| | Go | Blood | |
| --- | ---: | ---: | --- |
| Open a 1 MB Markdown file | 8.7 s | **0.14 s** | **63× faster** |
| First paint, 100 files | 80 ms | **3.4 ms** | **24× faster** |
| CPU per file write, 20,000 files | 120 ms | **6 ms** | **20× less** |
| Binary | 11.7 MB | **2.2 MB** | **5× smaller** |

<div align="center"><sub>Same machine, same terminal, same files. <a href="#benchmarks">Full numbers and method below.</a></sub></div>

## Highlights

- **Follow mode** (`f`): the view jumps to whichever file was written last.
- **Live diffs** (`d`): what changed in a file since you started watching, as it changes.
- **Edit list** (`e`): every file written this session, newest first, with `+12 −3` line counts, `(new)`, `(deleted)` and `×4` for repeat writes. Step through it with `[` and `]`.
- **Fading highlight**: fresh writes glow, then cool back to normal over a minute.
- **ICM aware**: stage folders, `CONTEXT.md` contracts and `check.md` verdicts are marked in the tree, and `o` names the **next stage** to work on.
- **Rendered Markdown and coloured source**: tables, task lists, quotes and code blocks, plus syntax colours in source files you open directly. `r` shows the raw text.
- **Eight themes**, neon included. Press `T` to cycle.
- **Sips resources**: about 4 MB of memory on a small workspace and 0.1% of one core at rest.

It works on any folder. In one that isn't an ICM workspace, it is a fast live tree and file viewer.

## Quick start

You need [Blood](https://github.com/anomalyco/blood) 0.0.30 on Linux.

```bash
git clone https://github.com/rh1gmus/ICMMon-BLOOD.git
cd ICMMon-BLOOD
blood build icmmon.cli.main -o ./icmmon

./icmmon fixtures/sample-workspace     # try it on the bundled sample
./icmmon --follow path/to/workspace    # then on your own
```

Start your agent in another terminal and watch. Press `d` for diffs, `e` for the edit list, `o` for the stage summary and `?` for help. To run it from anywhere, copy `icmmon` to a folder on your `PATH`.

## Benchmarks

Medians from a 2012 quad-thread Core i7-3770, both programs in the same 120x36 pseudo-terminal. "To screen" is timed until the text is drawn.

| | Files | Go | Blood | |
| --- | --- | ---: | ---: | --- |
| **First paint** | 100 | 80 ms | **3.4 ms** | 24× |
| | 20,000 in 400 folders | 196 ms | **64 ms** | 3× |
| | 20,000 in 10,000 folders | 511 ms | **190 ms** | 2.7× |
| **File write to screen** | 100 | 171 ms | **151 ms** | |
| | 20,000 in 400 folders | 255 ms | **156 ms** | |
| | 20,000 in 10,000 folders | 421 ms | **159 ms** | 2.6× |
| **CPU per write** | 100 | 12 ms | **1 ms** | 12× |
| | 20,000 in 400 folders | 120 ms | **6 ms** | 20× |
| | 20,000 in 10,000 folders | 291 ms | **9 ms** | 32× |
| **Memory after 10 writes** | 100 | 22 MB | **4.4 MB** | 5× |
| | 20,000 in 400 folders | 71 MB | **27 MB** | 2.7× |
| | 20,000 in 10,000 folders | 92 MB | **38 MB** | 2.5× |
| **CPU at rest** | any | 0.9–1.0% | **0–0.1%** | |
| **Open a 1 MB Markdown file** | 1 | 8.7 s | **0.14 s** | 63× |

**Write to screen can't go below 150 ms.** Both programs wait that long for a burst of writes to settle. Take that wait away and the work itself is 1 to 9 ms in Blood against 21 to 271 ms in Go.

```
Work per write, past the 150 ms wait (20,000 files in 10,000 folders)

Go     ████████████████████████████████████████████████████████  271 ms
Blood  ██                                                          9 ms
```

**Why it's faster.** Much of this is design, so don't read it as a contest between languages. The Go version rescans the whole tree after each change. This one rereads only the folders that changed and updates one tree in place. The main loop sleeps until a key, the watcher or the clock wakes it, and Markdown is drawn straight from parse events. Blood adds native code with no garbage collector.

Exact figures, method and caveats are in [bench/results.md](bench/results.md). To check them on your own machine:

```bash
python3 bench/bench.py go=/path/to/icmmon-go blood=./icmmon
```

## Go or Blood?

Both show the same thing with the same keys and flags. Choose by where you run it:

| | [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) | ICMMon-BLOOD |
| --- | --- | --- |
| Windows and macOS | ✓ | not tested |
| Runs in a browser | ✓ | — |
| `go install`, prebuilt binaries | ✓ | build from source |
| Large workspaces and big files | works | **much faster** |
| Small servers and always-on panes | works | **lighter** |
| Syntax colours in source files | in Markdown only | ✓ |
| Language maturity | stable | early pre-alpha |

## What ICM is

ICM (Interpretable Context Methodology, [arXiv:2603.16021](https://arxiv.org/abs/2603.16021)) uses folder structure as agent architecture. Numbered folders carry the order of work, a `CONTEXT.md` in each folder says what that step reads, does, writes and how it is checked, and plain Markdown files carry state. ICMMon is a window onto those files:

| You see | Meaning |
| --- | --- |
| **AGENTS.md** in bold | The workspace entry file. ICMMon opens on it. |
| `CLAUDE.md → AGENTS.md` | A one-line pointer file for another agent. |
| `◆` on a folder | It has a `CONTEXT.md` contract. Select the folder to read it. |
| `◇` on a `NN_name` folder | A stage with no contract yet. |
| `✓` / `✗` on a folder | The first line of its `check.md` says `pass` or `fail: <why>`. |
| `_shared/` and other `_` folders, dimmed | Workspace folders, sorted to the top. |
| `[!] name`, glowing | Written in the last minute (change with `--hot`). |
| `[2m]` after a folder | The newest write anywhere inside it. |

This repository is an ICM workspace itself, so you can point ICMMon at its own source.

## Keys

| Key | Does |
| --- | --- |
| `↑` `↓` `←` `→` (`k` `j` `h` `l`) | Move, collapse and expand |
| `Enter`, `Tab` | Open; switch between the tree and the view |
| `PgUp` `PgDn`, `g` `G` | Page, top, bottom |
| `f` | **Follow** the most recently written file |
| `d` | **Diff** since the session started |
| `e`, then `[` `]` | **Edit list**, then step older or newer |
| `o` | **Stage summary** and the next stage |
| `c` | Start a new session: diffs count from now |
| `r` | Rendered or raw |
| `s`, `t` | Sort menu; flat newest-first list |
| `/` | Filter by name |
| `.` | Show or hide dot files |
| `R` | Rescan now |
| `T` | Next theme |
| `?` or `F1`, `q` | Help, quit |

The session snapshot keeps the text of files up to 2 MiB each and 64 MiB in all. Larger files are still listed when written, without a diff.

## Flags

| Flag | Default | Does |
| --- | --- | --- |
| `--follow` | off | Start in follow mode |
| `--sort` | `name` | `name`, `recent`, `size` or `type` |
| `--flat` | off | Start in the flat newest-first list |
| `--raw` | off | Show Markdown source |
| `--hidden` | off | Show dot files and folders |
| `--ignore` | `.git`, `node_modules` and others | Comma-separated names to skip |
| `--theme` | `default` | Colour theme; `--theme list` describes them. `ICMMON_THEME` sets the default |
| `--no-bg` | off | Keep your terminal's own background |
| `--style` | `auto` | Markdown style: `auto`, `dark`, `light`, `notty`, `dracula`, `tokyo-night`, `pink`, `ascii` |
| `--poll` | off | Poll at this interval instead of using file events |
| `--hot` | `1m` | How long a write stays marked `[!]` |
| `--no-session` | off | Skip the start-up snapshot |
| `--version` | | Print the version |

ICMMon uses file events and the title bar says `● LIVE`. On network shares, or Windows folders under WSL's `/mnt/c`, events may not arrive, so use `--poll 2s`. If the system runs out of file watches, ICMMon switches to polling by itself and the title says so. It also honours `NO_COLOR`.

## Themes

```bash
./icmmon --theme neon          # pick one at start
export ICMMON_THEME=matrix     # make it your default
```

| | |
| --- | --- |
| **default**: your terminal's own background<br>![default](docs/themes/default.svg) | **neon**: hot pink and cyan on deep indigo<br>![neon](docs/themes/neon.svg) |
| **matrix**: green phosphor on black<br>![matrix](docs/themes/matrix.svg) | **techno**: electric blue, acid yellow selection<br>![techno](docs/themes/techno.svg) |
| **acid**: toxic lime and teal<br>![acid](docs/themes/acid.svg) | **ultraviolet**: violet and orchid<br>![ultraviolet](docs/themes/ultraviolet.svg) |
| **redline**: warning-light red and amber<br>![redline](docs/themes/redline.svg) | **cream**: near-black ink on soft cream<br>![cream](docs/themes/cream.svg) |

## Under the hood

```
src/icm/       naming rules, tree, sorting, filtering     pure
src/diff/      Myers line diff and edit records           pure
src/engine/    session and key handling, as a state machine   pure
src/io/        scanning, bounded reads, file watching
src/tui/       drawing, themes, Markdown, syntax colours
src/cli/       flags and the main loop
bench/         the Go and Blood benchmark, and its results
fixtures/      the sample workspace the tests run against
_tools/        link checker, and shots.py, which draws the pictures here
```

The three pure packages declare `caps: []` in their manifests: no files, no clock, no terminal. The logic that decides what you see runs in tests without any of them, including a property test that throws random keys and writes at the state machine and checks that the cursor, scrolling and edit list stay consistent.

## Hacking on it

```bash
blood check                       # types and ownership
blood test                        # all 115 tests
blood lint
python3 -I _tools/links.py .      # every link and contract input resolves
python3 _tools/shots.py           # redraw the demo and theme pictures (needs tmux)
```

Agents and humans both start at [AGENTS.md](AGENTS.md). Issues and pull requests are welcome; bug reports help most with your terminal, the command you ran and a small folder that shows the problem.

## Limits

- Tested on Linux x86-64 only. Blood is early pre-alpha, so expect this to need changes with new Blood releases.
- Polling hasn't been tried on WSL or network shares yet.
- One test, "the watch loop wakes once for a settled burst…", depends on timing and fails now and then.
- Files over 2 MiB show their first 2 MiB. Code over 256 KiB is shown without colours. Binary files aren't shown.
- The filter ignores case for ASCII letters only, and pasted text is ignored.
- [CONTEXT.md](CONTEXT.md) lists every known difference from the Go version.

## Credits

- [Interpretable Context Methodology](https://github.com/RinDig/Interpretable-Context-Methodology) by Van Clief and McDermott, and the [icm-architect](https://github.com/RinDig/icm-architect) skill, whose conventions ICMMon reads. ICMMon is an independent project and is not affiliated with them.
- [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO), the original, and the [Charm](https://charm.sh) libraries whose look its Markdown styles follow.
- [Blood](https://github.com/anomalyco/blood) and its `terminal`, `watch`, `md` and `syntax` packages.
- Ported with OpenCode and Claude Code.

## License

[MIT](LICENSE)
