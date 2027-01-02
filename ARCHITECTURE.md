# ICMMon-Blood architecture

A live terminal monitor for ICM workspaces. The pure core decides *what* to show; the edges do I/O and draw it.

## How it works

```mermaid
flowchart TD
    A[CLI args + env\nsrc/cli/main.blood + args.blood] --> B[io.scan / resolve_root\nscan tree, roles, checks, sizes, mtimes]
    B --> C[engine.Model\npure session state]
    C -->|boot: take snapshot| D[io.take_snapshot\nbounded per-file baselines]
    D --> C

    subgraph LOOP[Main loop - sleeps until key / watcher / clock tick]
      W[io.watch_loop\nwatch pkg events or poll fallback] -->|changed paths| Q[dirty queue / coalesce]
      K[terminal input\nkeys, resize, bg] --> U[engine.Model.update\nKey/Resize/Tick/Changed/ViewLoaded]
      Q --> U
      U -->|Effects: Scan/Load/LoadDiff| IO[io perform\nrescan paths / load file / load baseline+current]
      IO -->|ScanDone/FileLoaded/DiffLoaded| U
      U --> V[tui.content + tui.frame\nspan lines + layout]
      V --> T[terminal.Screen present\ndiffed cell flush]
    end

    subgraph PURE[Pure packages - caps: []]
      ICM[icmmon.icm\nkinds, stage/check parsing\nworkspace detect, sort/filter, tree walk]
      DIFF[icmmon.diff\nline split, Myers diff\nhunks, edit aggregation]
      ENG[icmmon.engine\nModel state machine\nsession plan/observe\nsnapshot caps]
      ICM --> ENG
      DIFF --> ENG
    end

    subgraph EFFECTFUL[Effectful edges]
      IO2[icmmon.io\nscan, bounded reads\nwatch/poll, snapshot load]
      TUI[icmmon.tui\nframe, markdown, highlight\ntheme, terminal host]
      CLI[icmmon.cli\ncomposition root\nprovides Host/Libc/Clock/Fs/Stdio/Tty]
    end

    CLI --> IO2
    CLI --> TUI
    IO2 --> ENG
    TUI --> ENG
    IO2 -. uses .-> ICM
    TUI -. uses .-> ICM
    TUI -. uses .-> DIFF
```

## Data flow (one change)

1. **Watch**: `io.Feed`/`watch` receives OS events (or poll stamps) and reports changed paths; bursts are coalesced.
2. **Plan**: `engine.Model.update(.Changed)` marks scan dirty. `cli` asks `io` to rescan only affected folders (`scan_paths`), in place.
3. **Observe**: `engine.Session.plan` compares scanned file metadata to held baselines and returns only files that need bytes. `io.load_one` reads bounded prefixes; `Session.observe` updates baselines/touched records.
4. **Render**: `tui.content` builds view lines (Markdown via `md` parse events, or syntax-highlighted source). `tui.frame` composes title/tree/view/keybar and overlays; `terminal.Screen` flushes only changed cells.
5. **Session model**: edit records keep baseline-vs-current line counts (`+/-`, new/deleted/binary/too-big), repeat-write counts, and recency for the hot marker.

## Package map

| Package | Purity / caps | Responsibility |
|---|---|---|
| `icmmon.icm` | pure, `caps: []` | ICM kinds, `NN_name` stages, `check.md` verdict parsing, workspace detection, sort/filter/tree helpers |
| `icmmon.diff` | pure, `caps: []` | line splitting/normalization, Myers diff (`MAX_EDITS` fallback), hunks, edit-record aggregation |
| `icmmon.engine` | pure, `caps: []` | `Model`/`Msg`/`Effect` state machine, session snapshot plan/observe, view/filter/follow selection, byte caps |
| `icmmon.io` | effectful, `Fs/Clock/Env` (+FFI via `watch`) | root resolve, tree scan/rescan, bounded file reads, snapshot load, OS watch + polling fallback, wake feed |
| `icmmon.tui` | effectful, `Fs/Clock/Env/Stdio/Tty` | terminal host, key decode, frame/layout, tree/view/help rendering, Markdown + syntax styling, themes |
| `icmmon.cli` | effectful composition root | arg/env parsing, service provision, main loop, effect dispatch, exit codes |

## Boundaries / invariants

- `icm`, `diff`, `engine` contain no `std.sys.Fs/Clock/Tty`, no `std.time.wall_ns`, no `std.os.*`.
- `engine` never imports `io`/`tui`/`cli`; it emits `Effect` values and consumes `Msg`/data.
- `io` owns all filesystem/watch access and enforces snapshot byte caps (`per_file`, `total`).
- `tui` owns terminal mode/alt-screen lifecycle; rendering is driven by model+content data.
- `cli` is the only place that wires real platform services.
