# src - Blood implementation packages and effect boundaries

One job: hold the Blood packages for the port, with pure core logic separated from filesystem, clock and terminal effects.

## Inputs
- Reference (every run): `../00_intake/reference-port.md`
- Reference (every run): `../01_context/blood-capabilities.md`

Do NOT load: other repository docs, [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) internals, or sibling contracts unless the task crosses that boundary.

## Layer map

| Folder | Purity | Job | Depends on |
|---|---|---|---|
| `icm/` | pure | ICM naming, contract/verdict parsing, workspace detection, sorting comparators | nothing effectful |
| `diff/` | pure | line splitting, Myers diff, hunks, edit stats/aggregation | nothing effectful |
| `engine/` | pure | session/follow/filter/sort/mode state machine and coalesced updates | `icm`, `diff` types |
| `io/` | effectful | scanning, stat/metadata, ignore/hidden, bounded snapshots, file loading, watch events + polling fallback | `icm` pure parsers, `engine` data types |
| `tui/` | effectful | alt-screen renderer, viewports, key dispatch, stage/diff/edit views, themes, clean teardown | `engine`, `diff`, `icm` types |
| `cli/` | effectful | flags/env parsing, composition root, wiring `io` + `engine` + `tui`, exit codes | all layers |

Dependency direction: `cli` -> `tui` -> `engine` -> `diff`/`icm`; `io` -> `engine`/`icm`; `engine` never depends on `io`/`tui`/`cli`. Workspace and package manifests are in place (Phase 1): root `workspace.blood`, per-package `package.blood`, pure layers set `caps: []`, and `package.lock` pins the `verify` test dependency.

## Outputs
- Blood packages under `src/icm/`, `src/diff/`, `src/engine/`, `src/io/`, `src/tui/`, `src/cli/` (all six implemented with tests).

## Check
Each layer's `CONTEXT.md` check passes; `python -I _tools/links.py ../` reports zero broken links or inputs; pure packages show no `std.sys.Fs`, `std.sys.Clock`, `std.sys.Tty` or `std.time.wall_ns` usage.
