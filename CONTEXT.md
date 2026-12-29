# ICMMon-Blood - port Go ICMMon into a Blood TUI watcher

One job: carry the port from reference parity through pure core layers, effectful watcher/TUI and fixture verification.

## Inputs
- Reference (every run): `00_intake/reference-port.md` (Go parity targets and source map)
- Reference (every run): `01_context/blood-capabilities.md` (verified toolchain and package constraints)
- Working (this run): [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) (golden Go reference source)

Do NOT load: the whole Go archive, embedded images/GIFs, or other layers' contracts unless your task crosses that boundary.

## Process
1. Step 0 (done): scaffold contracts and capture reference/capability notes.
2. Phase 1: verify toolchain, add workspace/package manifests, define core types and deterministic orderings.
3. Phase 2: implement pure `src/icm/` and `src/diff/` with property and edge-case tests.
4. Phase 3: implement pure `src/engine/` state machine and `src/io/` watcher with coalescing and polling fallback.
5. Phase 4: implement `src/tui/` and `src/cli/` terminal presentation and flag parsing.
6. Phase 5: port fixtures and run headless parity and TTY smoke tests.

## Status
- Step 0 scaffold complete. `00_intake/check.md` and `01_context/check.md` pass.
- Phase 1 complete: `workspace.blood` + per-layer manifests with capability budgets and locked `verify` test dependency; core value types for ICM/tree/stages, diff/edit records, session snapshots, theme/config; deterministic name/recent/size/type ordering with `_` meta-folder placement.
- Phase 2 complete: pure ICM classifier (`check.md` verdict parsing/rollup, workspace detection, frontmatter/title/Markdown naming) and tree view helpers (flatten/filter/ancestors/flat files/find/newest); pure line diff (CRLF/no-trailing-newline splitting, Myers with `MAX_EDITS` fallback, hunks) and edit-list aggregation (binary/oversized metadata, repeat writes, ordering); pure snapshot cap planner in `engine/`; 54 workspace tests pass (`blood check`, `blood test`, `blood lint`, pure-layer capability grep and links clean).
- Phase 3 complete: pure session tracker (`plan` -> load -> `observe`) and state machine in `src/engine/`; scanner, bounded loads and event/poll watcher in `src/io/`. A randomised key/write property test covers the invariants.
- Phase 4 complete: span-based renderer, themes, Markdown, diff and stage panes in `src/tui/`; flags and main loop in `src/cli/`.
- Phase 5 complete except the manual checks listed below: `fixtures/sample-workspace/` ported, end-to-end fixture tests in `src/cli/fixture_tests.blood`, and a tmux side-by-side run against the Go binary at 80x24 and 120x36.
- Build features complete: the main loop sleeps until a key, the watcher or the clock wakes it, and rescans only the folders that changed, in place. The tree is held once: no index map, no full path per node, and the snapshot is read straight into the session. Markdown is drawn from `md` parse events in full Glamour-like styles, and code is coloured with `syntax`. 115 workspace tests pass.

Build and run: `blood build icmmon.cli.main -o ./icmmon`, then `./icmmon [flags] [folder]`.

## Differences from Go
- Markdown follows the Glamour layouts and colours with some changes: no blank first line, wrapped list items keep their indent, loose list paragraphs stand apart, and tables take the width they need. `ascii` draws only ASCII, bullets included.
- Source files opened directly are coloured too (Go shows them plain). `r` still shows any file plain.
- Colours cover the languages of the `syntax` package plus Go, HTML and CSS, which have small lexers of their own in `src/tui/highlight.blood`. Java, C#, PHP, Ruby, Lua and a few more use the generic lexer. Go raw strings in backticks are not coloured. Code over 256 KiB is shown plain.
- Help drops its legend below 32 rows so it fits; Go's overflows an 80x24 window.
- The filter edits at its end only (typing, Backspace, Ctrl+U), and pasted text is ignored.
- Name filtering and matching ignore case for ASCII letters only.
- `R` and `.` rescan through the same queue as the watcher, so changes during a scan collapse into one more scan. They always read every folder, even when they join a scan the watcher queued.
- A scan that fails is tried again in full every second until it works.
- When the system has no file watches left (`fs.inotify.max_user_watches`), the watcher switches to polling and the title shows it; Go keeps going with some folders unwatched. Checked by hand in a user namespace with `user.max_inotify_watches` set to 10, not by a test.

## Not verified
- Screen restoration after a crash (trap) relies on `terminal.Host`; only `q`, Ctrl+C and SIGTERM were tested.
- WSL, network-share and bind-mount polling were not tried; `--poll` was tested on a local disk.

## Check
Each working layer's `CONTEXT.md` check passes, and `python -I _tools/links.py` reports no broken links or inputs.
