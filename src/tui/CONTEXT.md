# src/tui - terminal renderer, views and input dispatch

One job: render engine state into terminal UI frames and translate terminal input into engine events, with clean alt-screen teardown.

## Inputs
- Working (this run): `../../00_intake/reference-port.md` (keybindings, panes, themes, markers parity targets)
- Reference (every run): `../../01_context/blood-capabilities.md` (verified pkg/tui, pkg/terminal, md and theme/package notes)

Do NOT load: `../io/` internals, `../cli/`, or [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) images.

## Process
1. Build terminal renderer on `pkg/tui`/`pkg/terminal` (or documented Blood terminal primitives): tree pane, flat newest-first pane, edit list, right pane file/diff/stage summary, title/status bars, help overlay.
2. Implement view interactions: Markdown rendered vs raw source viewport, scrolling, collapse/expand, pane focus, filter input, sort menu, theme cycling (`T`), hot-write fading highlight (`--hot`), `[!]` markers and `[2m]` ages.
3. Map keys in `../../00_intake/reference-port.md` to engine intents; handle `SIGWINCH` resize and clean restoration of the terminal on normal exit, signals and panics.
4. Decouple theme/style state from raw escape emission so headless snapshot tests can assert rendered plain/styled output.
5. Draw Markdown from `md` parse events (`markdown.blood`, wrapped by `flow.blood`) in the styles in `theme.blood`, and colour code in `highlight.blood`. Clean decoded text again: entities can spell escape codes. Record differences from Glamour in `../../CONTEXT.md`.

## Outputs
- Effectful Blood package in `src/tui/` (manifest and tests added in Phase 1/4; tests in sibling `*_tests.blood`).

## Check
`blood check` and `blood test` pass once the package manifest exists; headless snapshot tests cover 80x24 and 120x36 layouts and key dispatch. Manual TTY smoke test confirms alt-screen teardown restores terminal after `q`, interrupt, and panic.
