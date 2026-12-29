# src/engine - session and view state machine (pure)

One job: decide UI/session state transitions from supplied events, snapshots and timestamps, with zero I/O or clock access.

## Inputs
- Working (this run): `../../00_intake/reference-port.md` (keys, follow/session/stage-summary parity targets)
- Reference (every run): `../../01_context/blood-capabilities.md` (Blood types and verify tooling)

Do NOT load: `../io/`, `../tui/`, `../cli/`, or [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO).

## Process
1. Define `SessionSnapshot`, `Config`, `Theme` selector, pane/mode/sort/filter state and explicit input events (scan batch, watch batch, tick, key intent, session reset result).
2. Port transitions for `f`, `d`, `e`, `[`, `]`, `c`, `o`, `t`, `r`, `.`, `/`, `s`, `T`, `R`; stepping pauses follow, `f` resumes and jumps to newest.
3. Port session baseline lifecycle: `c` resets baseline cleanly, deleted files stay inspectable in edit list, oversized/binary files remain metadata-only, rapid writes between ticks coalesce into one batch/touch.
4. Port stage summary selection: first numbered stage whose check is not pass, with reason, plus edit counts per stage; no sorting/I-O inside the transition other than pure helpers.
5. Model check invariants with `pkg/verify` in Phase 3.

## Outputs
- Pure Blood package in `src/engine/` (manifest and tests added in Phase 1/3; tests in sibling `*_tests.blood`).

## Check
`blood check` and `blood test` pass once the package manifest exists; Phase 3 model/property tests prove stepping pauses follow, `c` resets baseline, deleted entries remain, and coalesced batches collapse rapid writes. Sources contain no `needs { std.sys.* }`, `std.sys.Fs`, `std.sys.Clock`, `std.sys.Tty` or `std.time.wall_ns`.
