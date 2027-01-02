# Blood Capabilities - verified on 2026-12-29

Toolchain probe:

- `blood --version` -> `blood 0.0.25 (store vintage #e480e909)`
- Binary wrapper at `/root/.local/bin/blood` runs `/root/.local/blood/blood` through `qemu-x86_64-static -cpu max` with `BLOOD_CPU=generic` (observed in the wrapper script). Expect emulated execution overhead for tests/builds.
- `blood toolchain list` -> `no toolchains installed` (uses the provided 0.0.25 compiler).
- Environment has no `workspace.blood`/`package.blood` yet; `blood map`/`blood pkg info` require one, so a throwaway package in `/tmp/opencode/testws` was used to verify std signatures.

## Terminal / TUI

From `blood guide ui` and `blood guide packages`:

- `pkg/tui`: retained-frame terminal UIs with whole-cell integer layout, focus, widgets, `View<Msg>`, `TestApp`, `tui.Runtime.new<Msg>(cols, rows, theme, caps, cfg)`, `tui.run(mut rt, mut state, config, wch, rx_ch, draw, on, on_event)`, `rt.render(now_ns, draw)`, `rt.flush(mut h)`.
- Builders: `v.col`/`row`/`box`/`scroll`/`overlay`/`rich`; leaves `text`, `text_untrusted`, `span`, `button`, `canvas`, `input_box`, `tui.text_input`; `tui.VList` for lists.
- `pkg/terminal`: `terminal.Screen.new(look, cols, rows)`, `terminal.has_term_hazard`, `terminal.sanitize`, `s.str_width()`, `u.keys_from_start()`, `u.read_event(input)`, `u.wait_deadline(app_deadline)`, `u.present(rev)`, `h.show(mut u, bytes)`.
- Text fitting/wrapping helpers live in `pkg/ui/tokens` (`fit`, `wrap_break`) and `pkg/terminal`; the guide states `pkg/tui` has zero C dependency and no `pkg/ui` desktop/GPU dependency.
- Package listing also names `terminal`, `tui`, `vt` (terminal emulator without window), `pty`, `color`, `ansi`.
- `std.sys.Tty` has `prompt_no_echo`; raw-mode/alt-screen/input decoding are expected through `pkg/terminal`/`pkg/tui` and must be verified in Phase 1 when packages are fetched.
- **Risk for Phase 4:** exact alt-screen teardown on normal exit, signals and panics, `SIGWINCH` resize, and key decoding parity need a small spike in Phase 1/4. Do not assume Bubble Tea semantics.

## Filesystem, watch and time

From `blood guide std` and `blood map --sig` (in a temporary Blood workspace):

- `std.sys.Fs` offers `read`, `read_text`, `write`, `write_text`, `read_regular_bounded`, `read_regular_bounded_nofollow`, `list(str)->Vec<std.sys.DirEntry>`, `exists`, `lstat(str)->std.sys.Stat`, `open`/`close`, `make_dir_all`, `create_dir`, `copy_file`, atomic/durable writes. `std.path` has `join`, `parent`, `normalize`, `relative`, `OsPath`.
- `std.sys.Stat` exists; helper `stat_mtime`/`stat_size` operate on `std.os.CStat`/`std.os.Timespec` and `std.os.BorrowedFd.fstat` is available. `std.sys.DirEntry` fields still need exact lookup in Phase 1 (`blood map --docs`), but scanning metadata is feasible without FFI.
- File watching packages are listed in `blood guide packages`: `watch` and `watch.cabi` ("watches a directory tree for changes, also from C"). `walk` walks directories following `.gitignore`. These are **not yet fetched** (`blood pkg info` failed only because no manifest exists, not because the package is absent from the compiler's package list); Phase 3 must `blood pkg add watch` (or wrap) and verify event batching/poll fallback APIs.
- `std.time`: `Timestamp`, `Instant`, `Duration`, `sleep`, `wall_ns`, parsing/formatting; `std.sys.Clock` service with `Clock.Fixed` and `Clock.Test` layers for deterministic tests. Pure layers should still take timestamps as values to satisfy the port plan's zero clock calls.
- `std.sys.MemFs` and `std.test.TempDir` (`with_prefix`, `new_in`, `join`, `close`) support deterministic FS tests.

## Diff, Markdown and text

From `blood guide std`, `blood guide packages`, `blood guide bytes`:

- First-party packages listed: `diff` ("diffs, patches and three-way merges"), `md` ("Markdown and GFM to HTML or terminal text"), `regex`, `syntax`, `ansi`, `fuzzy`. Not yet fetched into a manifest; Phase 1/2 must add and inspect their exact APIs.
- The port plan requires pure `src/diff/` with Go-compatible hunk/line semantics (CRLF, no-trailing-newline, `MaxEdits=2000` approx fallback). Using `pkg/diff` is optional only if its output can be mapped to the same deterministic `DiffHunk` model; otherwise port Myers directly in Blood.
- `std.text` has `.lines()`, `.split()`, `.replace()`, `.starts_with()`, `.ends_with()`, `.trim()`, char iteration; `std.bytes` has zero-copy views, `find_byte`, line helpers, `next_line`; `str.to_lower` is not listed in the cheat-sheet snippet, so case-insensitive comparisons need verification/use of `std.text` helpers or byte-level ASCII lowering in Phase 1.
- `std.sys.Stdio` has `eprintln`, `read_in`, `write_out`, `Stdio.Capture` test control. `std.Fs` fails with `std.sys.IoError`/`std.Malformed`.
- No regex module in `std`; `pkg/regex` exists if needed, otherwise port stage matching (`^\d{2,}_(.+)$`) as simple byte logic (pure, avoids dependency). The port plan requires pure layer anyway.

## Language and verification constraints

From `blood guide effects`, `blood guide testing`, `blood guide traps`, `blood guide packages`:

- Effects are explicit: `fn f() -> U needs { S } fails { E }`; `provide { layer } { ... }` at roots; `defer`/`errdefer` for cleanup; `caps` in `package.blood` can restrict host access (`.Fs .Net .Process .Env .Stdio .Tty .Clock .Random .Db .Scheduler` or `[]`). Use `caps: []` plus code review to enforce pure layer boundaries once manifests exist.
- Tests: `test "name" { assert ... }`, `*_tests.blood` siblings, attributes `@tag`, `@skip`, `@timeout`, `@target`, seeded `(seed: u64)` tests, `provide` for layers.
- Property/model testing: `pkg/verify` `verify.property(seed:, trials:)`, `verify.spec<M, S, A>`, `explore`, `conformance`, `verify.simulate`. Phases 2 and 3 of the port plan want property and state-machine checks; add `verify` as a test dep in Phase 1.
- `blood test` flags: `-k`, `--list`, `--tag`, `--seeds`, `--seed`, `--fuzz`, `--replay`, `--dev`/`--release`, `--trace`, `--show-output`.
- **Not available / gotchas:** no imports beyond prelude (`std.*`/`bind`/`cli`/`abi` full paths); no `dyn`, associated types or generic trait methods; no `String`; no `Map.iter()`/`Vec.iter()` (use `for_each`); closures cannot be stored except `fn` pointers; `untyped_literal` needs type annotations; `region`/`recur` are keywords; checked arithmetic traps on overflow.
- `blood guide packages` manifest: one `package.blood` per package, `workspace.blood` groups members; `blood new [PATH]` / `--workspace` scaffolds. `blood check`/`test` refuse outside a manifest tree (exit 2).

## Phase 1 findings (resolved 2026-12-29)

1. **Manifests created.** Root `workspace.blood` lists the six members under `src/`. Each member has `package.blood` with names `icmmon.{icm,diff,engine,io,tui,cli}` (dot names avoid collisions with Blood's `tui`/`diff` packages). Pure `icm`, `diff`, `engine` have `caps: []`; `io` has `[.Fs, .Clock, .Env]`; `tui` has `[.Fs, .Clock, .Env, .Stdio, .Tty]`; `cli` has the same plus workspace dep caps. `verify` is locked as a `test_dep` in `package.lock`.
2. **Candidate packages inspected** in a throwaway workspace with `blood pkg lock --offline` and `blood map --sig`/`blood show --docs`:
   - `verify`: `verify.property(seed:, trials:) { mut t => ... }`; `t.draw<T>()`, `t.pick(n)`, `Model`/`spec` for Phase 3 state models. Works on the Phase 1 natural-order property test.
   - `watch`: `Config { ignore: Vec<str>, coalesce_ms: u64 (default 50), gitignore: bool }`; `Watch.open(cfg)` returns linear `Watch`; `Watch.attach(root) -> Option<u32>`, `Watch.next_batch(wait_ms, out) -> u64`, `Watch.rescan`, `Watch.overflow`/`take_overflow`, `Watch.close(move w)`, `Core.is_ignored`. `Coalescer` already does per-path last-event-wins in deterministic insertion order; set `coalesce_ms: 150` to match Go settle window. Package needs `caps: [.Clock, .Env, .Fs]`, `allow_ffi: true`; transitive `walk` grant needs `caps: [.Env, .Fs]`, `allow_ffi: true` when wired in Phase 3.
   - `terminal`/`tui`: `tui.Runtime.new<Msg>(cols, rows, theme, caps, RunConfig)`; `tui.run(mut rt, mut state, config, wch, rx_ch, draw, on, on_event) -> i32`; `RunConfig` controls `alt_screen`, `inline_rows`, `tick_ms`; `tui.TestApp` gives headless `feed_bytes`/`press`/`resize`/`text`/`row`; `terminal.Host.open/close` owns raw entry and mode teardown. Both packages need `caps: [.Env]`, `allow_ffi: true` when wired in Phase 4.
   - `md`: `md.Renderer.ansi(width, flavor)`, `feed`/`finish_into`, `md.to_ansi(src, width)`; pure enough to call from `tui` rendering in Phase 4.
   - `regex`: `Matcher.compile(pattern, options)` and `matches`/`find`; not needed for stage names because the `NN_name` rule is simple byte logic and pure layer avoids the dependency.
   - `diff`: official package exists but needs `allow_ffi: true` plus ten `allow_callbacks`; skipped in favour of the planned pure Myers port in `icmmon.diff`.
3. **Filesystem metadata confirmed.** `std.sys.DirEntry` has only `name`, `kind`, `hidden`; size and mtime require `std.sys.Fs.stat(path)` (or `lstat`), whose `std.sys.Stat` exposes `len: u64` and `modified: std.time.Timestamp` with `ns: i64` (nanosecond precision, sufficient for session change detection). `Fs.stat`/`lstat` do not follow symlink targets; `Fs.resolve` + stat (or `stat_follow_os`) resolves targets in Phase 3. `Fs.list` entries need one stat each.
4. **Terminal/signal spike (docs + source inspection).** `terminal.Host.open` enters raw mode plus `?1049h` alt-screen, hiding the cursor, and registers inverse writes with `std.os.ExitCleanup`; POSIX also publishes a crash snapshot in `std/rt/term_exit` before each write, so abnormal exits restore the screen. `Host.close` runs teardown and reports status. `terminal.Host.read` turns `SIGWINCH` and mode-2048 reports into synthetic resize events, and `tui.Runtime` calls `Runtime.resize`; `tui.run` closes the host on every loop exit (normal quit, error, and non-TTY). Ctrl+C is an input byte decoded as a key; process signals use `std.sys.Signals` if external termination watching is needed. Phase 4 still needs a manual TTY teardown smoke test for `q`, interrupt and trap/panic.
5. **qemu overhead measured.** Workspace `blood check` ~11.8 s; warm `blood test` (cached compiled tests) ~13 s; cold test compile/run ~30 s. Keep property trials modest and expect roughly ten-second minimum per check/test invocation.

## Found while building Phases 3-5 (Blood 0.0.25)
- `allow_ffi: true` is needed on every `Dep` on the path to a package that uses `std.os.Libc`; grants for third-party packages belong in `workspace.blood`, not a member package.
- Tests that provide `std.os.Libc` need `ffi: Ffi {}` in their package.
- `terminal.put_str_clipped` returns the end column, not the width drawn.
- `terminal.Winsize` fields are `ws_col` and `ws_row`.
- `try` on a call with two failure types must be bound to an `Option`.
- A slice kept past the borrow it came from needs `.clone()`.
- `md.to_ansi` emits SGR codes only; `src/tui/content.blood` turns them into themed spans.

## Found while upgrading to Blood 0.0.30 (2027-01-02)
- `Grant` entries in `workspace.blood` require `source: .Blood` (or `.Git { ... }`).
- `watch.Watch.open`, `attach`, `close` (alongside `pump` and `next_batch`) now require `std.os.Libc` in `needs`.
- `terminal.Host.open_options` now requires `std.sys.Env` in `needs` (already declared on `icmmon.tui.Term.open`).
- `terminal.Screen.read_event` now decodes legacy LF (`0x0A`) as `Event.Key('j', MOD_CTRL)` instead of `KEY_ENTER` (`CR`/`0x0D`, `CSI 13u`, `SS3 M` unchanged).
- `package.lock` for Blood 0.0.30 adds transitive dep `git.config 0.1.0` alongside updated `ansi`, `html`, `md`, `syntax`, `terminal`, `ui.tokens`, `verify`, `walk`, and `watch` at commit `c28f09053cb2`.
- `blood rewrite --to 0.0.30 --from 0.0.25` reports 0 automatic edits and 12 notes (all addressed or verified).
