# ICMMon-Blood

An ICM-aware context-folder and diff watcher TUI, ported from Go `project-ICMMon` into Blood.

## Where things live

| Path | What it holds |
|---|---|
| `00_intake/` | stable source inputs and parity targets extracted from [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) |
| `01_context/` | verified Blood 0.0.30 capabilities, package status and platform gaps |
| `src/` | Blood packages: pure `icm/`, `diff/`, `engine/` and effectful `io/`, `tui/`, `cli/` |
| `fixtures/` | ported sample ICM workspace and expected verdicts/diffs |
| `bench/` | `bench.py` times builds against each other; `results.md` holds the Go and Blood figures the README quotes |
| `docs/` | README pictures (drawn by `_tools/shots.py`) |
| `_tools/` | repo scripts; `links.py` checks every link and contract input, `shots.py` redraws the README pictures |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| starting or resuming the port | [CONTEXT.md](CONTEXT.md) and [src/CONTEXT.md](src/CONTEXT.md) | the current phase's check |
| checking Go parity behaviour | [00_intake/reference-port.md](00_intake/reference-port.md) | verify against [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) source |
| unsure what Blood can do | [01_context/blood-capabilities.md](01_context/blood-capabilities.md) | verify the package or gap in Phase 1 |
| editing a layer | its `CONTEXT.md` under [src/](src/CONTEXT.md) | run that layer's check |
| reporting pipeline status | scan `00_intake/check.md`, `01_context/check.md`, `src/*/` and `fixtures/` | report what exists |
| adding fixture cases | [fixtures/CONTEXT.md](fixtures/CONTEXT.md) | headless diff/state tests pass |

## The one rule

Pure layers (`src/icm/`, `src/diff/`, `src/engine/`) never read files, clocks or terminals; effects enter through `src/io/` and `src/tui/` as data passed across the boundary.
