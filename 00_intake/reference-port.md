# Reference Port - project-ICMMon parity targets

Source of truth: [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) (Go 1.24+, MIT, UI version `v0.3.0` in `internal/ui/model.go`).

## Go source map (golden reference)

| Go source | Behaviour to match | Blood owner |
|---|---|---|
| `cmd/icmmon/main.go` | flags, env defaults, `--theme list`, `--version`, exit codes 0/1/2, root path selection | `src/cli/` |
| `internal/icm/icm.go` | naming/kind classification, stage parse, `check.md` verdict, workspace detect, frontmatter/title/Markdown detection | `src/icm/` |
| `internal/tree/tree.go` | scanning options, ignore/hidden/symlink rules, sort comparators, flatten/files/find/newest/ancestors/filter | scan in `src/io/`, ordering/views in pure `src/icm/` + `src/engine/` |
| `internal/session/session.go` | snapshot limits, baseline, observe changes, repeated writes, new/deleted tracking, touched ordering | loads in `src/io/`, state logic in pure `src/engine/` + `src/diff/` |
| `internal/diff/diff.go` | line splitting (CRLF/no trailing newline), Myers diff, `MaxEdits=2000` approx fallback, hunks with 3 context lines, `Count` | `src/diff/` |
| `internal/preview/preview.go` | 2 MiB read cap, binary detection, markdown/raw rendering, frontmatter as yaml block, truncation notice | load in `src/io/`, render in `src/tui/` |
| `internal/watch/watch.go` | fs watcher, 150 ms settle/coalesce, polling fallback 2 s, forced `--poll` interval | `src/io/` |
| `internal/ui/model.go`, `view.go`, `panes.go`, `theme.go`, `themes.go` | key dispatch, panes, edit stepping, follow, session reset, stage summary, themes, help, status/title | `src/engine/` state + `src/tui/` rendering |
| `examples/sample-workspace/` | bundled ICM fixture with stages, contracts, checks, pointers, `_shared/` | `fixtures/sample-workspace/` |

## ICM classification parity

From `internal/icm/icm.go`:

- Files: `AGENTS.md` = entry; `CONTEXT.md` = contract; `check.md` (case-insensitive) = check; `_index.md` = index; exact pointer names `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `COPILOT.md`; otherwise plain.
- Folders: leading `_` = meta (`_shared`, `_templates`, `_tools`, `_meta`, `_archive`); `output` = output; `references` = references; `^\d{2,}_(.+)$` (two or more digits, underscore, non-empty name) = stage; otherwise plain.
- `ParseCheck`: skip leading blank lines; inspect first non-blank line trimmed and lowercased. Pass for `pass`, `pass:...`, or `pass ...`; fail for `fail`, `fail:...`, or `fail ...` with reason after `fail`, trimmed and with one leading `:` removed; anything else = unknown. Missing file = none. `ReadCheck` caps reading at 4096 bytes.
- Folder verdict: worst of direct `check.md` children and a direct child `output/` folder's merged verdict; rank fail > unknown > pass > none.
- Workspace detection: true when root has `AGENTS.md`, or root has `CONTEXT.md` next to at least one top-level stage folder or a `stages` folder.
- Title: first `# ` heading, skipping YAML frontmatter. Frontmatter starts with BOM-tolerant `---\n` or `---\r\n`, closes on a line `---` or `...`. Markdown extensions: `.md`, `.markdown`, `.mdown`, `.mkd` (case-insensitive).

## Tree, scan and ordering parity

From `internal/tree/tree.go`:

- Default ignored names: `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`, `.DS_Store`, `Thumbs.db`, `.idea`, `.vscode`.
- Ignore matches basename; dot names hidden unless hidden toggle is on. UI scan cap defaults to 50,000 entries and sets `Truncated`.
- Symlinks: resolve target for dir/size/ModTime display, but never descend into symlinked folders (loop prevention).
- Folder `Latest` = newest write of node or any descendant; `Total` = sum of descendant file sizes; folder counts as written when any file inside changes.
- Sort groups for `name`: meta `_` folders (group 0), other folders (1), entry/contract files (2, entry before contract), other files (3). Within groups use natural compare: lowercase, digit runs compared numerically, fallback bytes. `recent` = Latest desc; `size` = Total desc; `type` = folders first, then lowercase extension asc; all tie-break to name order.
- Flat view lists every file newest ModTime first, tie Rel ascending. Filter is case-insensitive substring on name and keeps ancestor folders. `Newest` returns newest file recursively.
- Sort menu (`s`) offers Name, Recent, Size, Type; shortcuts inside popup: `n` Name, `r` Recent, `z` Size, `t` Type.

## Session and diff parity

From `internal/session/session.go` and `internal/diff/diff.go`:

- Snapshot limits: per file 2 MiB, total held 64 MiB. Over-limit baselines are marked too-big and keep no text.
- Session `Observe` compares ModTime/presence: new files after session baseline get `Created`; deleted files stay in the edit list; a recreate clears `Deleted`; changes older than session start become their own baseline (e.g. newly shown dotfile); repeated writes increment `Writes`; writes between observations coalesce into the next observation.
- Edit list `Touched` sorted by `Last` desc then Rel asc. Diff stats are `Added`/`Removed` counts; binary or oversize files produce `NoDiff` metadata-only entries. Binary heuristic: NUL byte in first 8,000 bytes.
- Line split: normalize CRLF to LF, strip one trailing LF, empty string = no lines. Diff trims common prefix/suffix then Myers; if edit distance exceeds `MaxEdits = 2000`, report approximate (all old deleted, all new inserted). Hunks use 3 unchanged context lines and merge changes within `2*context` equal lines.
- Diff header in UI: `New file since`, `Deleted since`, `Changes since` + `+N −M`, plus `· K writes` when repeated. Approx shows a notice. Deleted files can still show their removal diff against baseline.

## Watch and coalescing parity

From `internal/watch/watch.go`:

- Event mode batches changed paths with default settle 150 ms. Poll mode scans on interval. If OS event setup fails, fall back to poll at 2 s. `--poll D` forces polling at `D`.
- Newly created folders are added to the watch tree in event mode. Ignored path parts are skipped. Events flush as one batch of paths. Title bar reports `● LIVE`, `● POLL 2s` etc.

## Key and flag parity

From `cmd/icmmon/main.go`, `internal/ui/model.go`, and README:

- Navigation: `↑`/`↓` (`k`/`j`), `←`/`→` (`h`/`l`), `Enter`/space open folder or focus file, `Tab`/`Shift+Tab` switch pane focus, `PgUp`/`PgDn` (`Ctrl+U`/`Ctrl+D`), `g`/`G` top/bottom.
- Modes: `f` follow toggle (on jumps to newest), `d` diff pane toggle (stays on while moving/following), `e` edit list toggle (newest first, deleted included), `[`/`]` step older/newer in edit list and pause follow, `c` restart session from now, `o` stage summary and next stage, `t` tree/flat toggle, `r` rendered/raw Markdown toggle, `/` filter (`Enter` keeps, `Esc` clears), `.` dotfile toggle, `s` sort menu, `R`/`Ctrl+R` rescan, `T` next theme, `F1`/`?` help (any key closes), `q`/`Ctrl+C` quit, `Esc` clears filter or returns focus.
- Stage summary: one row per numbered stage folder in natural order by Rel; contract `◆ yes` or `◇ missing`; check `✓ pass`, `✗ fail`, `? unclear`, or `—`; last write age; edited file count from session touches under that stage. Next stage = first stage whose check is not pass, with reason (`no check.md yet`, `its check says fail[: reason]`, `check.md doesn't start with pass or fail`); otherwise "Every stage's check passes."
- Flags: `--sort` (`name` default, `recent`, `size`, `type`), `--flat`, `--follow`, `--raw`, `--hidden`, `--ignore` (comma list), `--theme` (default from `ICMMON_THEME` or `default`; `list` prints descriptions), `--no-bg`, `--style` (`auto` default, `dark`, `light`, `notty`, `dracula`, `tokyo-night`, `pink`, `ascii`), `--poll DURATION`, `--hot DURATION` (default 1m), `--no-session`, `--version`. Invalid values print to stderr and exit 2. Positional: zero/one folder, default current directory; more than one = error exit 2.
- Themes in order: `default`, `neon`, `matrix`, `techno`, `acid`, `ultraviolet`, `redline`, `cream`. `T` cycles without saving. `--no-bg` keeps terminal background.
- Hot-write marker: freshly written files show `[!] name`; folders with recent writes fade equally; folder age shown `[2m]`; highlight fades over `--hot` window (default 1m).
- Preview details: max 2 MiB preview read, truncation note, binary placeholder, empty placeholder, frontmatter rendered as a yaml fence, tabs expanded to 4 spaces, CRLF normalized.

## Adaptation notes for Blood

- Keep Go `icmmon` as golden reference for keys, flags, parsing edge cases and non-ICM fallback behaviour.
- Structure layers as planned: `src/icm/`, `src/diff/`, `src/engine/` pure and deterministic; all filesystem, watcher, clock, terminal and env access lives in `src/io/`, `src/tui/`, `src/cli/`.
- Go `time.Time`/`os` calls become explicit data (timestamps, sizes, supplied text) inside pure layers.
- Theme/style configuration stays separate from raw terminal escape emission so headless snapshot tests can assert rendered output (port plan, section 3).
- `--no-session` remains the large-workspace escape hatch; session reset `c` creates a fresh baseline.
- Glamour/Lip Gloss theme nuances are expected not to match pixel-for-pixel; record intentional deviations in the phase notes/review contract.
