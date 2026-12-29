# src/icm - classify ICM names, checks and contracts (pure)

One job: decide ICM roles, verdicts and deterministic ordering from supplied names, bytes and timestamps, with zero I/O or clock access.

## Inputs
- Working (this run): `../../00_intake/reference-port.md` (ICM classification, verdict and ordering parity targets)
- Reference (every run): `../../01_context/blood-capabilities.md` (Blood language constraints)

Do NOT load: `../io/`, `../tui/`, `../cli/`, or assets in [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO).

## Process
1. Define `Entry`, `TreeNode`, `StageSummary`, ordering enums and ICM kinds/roles; accept timestamps, sizes and text bytes as inputs.
2. Port classification from `internal/icm/icm.go`: entry/pointer/contract/check/index files, `_` meta folders, `output`/`references`, stage regex `^\d{2,}_(.+)$`, workspace detection, frontmatter splitting, title extraction, Markdown detection.
3. Port `check.md` verdict parsing (`pass`, `fail: <why>`, unknown, none) and folder verdict merge rank fail > unknown > pass > none.
4. Port deterministic comparators (`name`, `recent`, `size`, `type`), natural case-insensitive numeric-name compare, `_` folder placement, entry/contract placement, flat newest-first order, filter and ancestor helpers.
5. Keep every function total/deterministic where possible; no `std.sys.*`, no wall clock, no filesystem.

## Outputs
- Pure Blood package in `src/icm/` (manifest and tests added in Phase 1/2; tests in sibling `*_tests.blood`).

## Check
`blood check` and `blood test` pass once the package manifest exists, and a search of sources finds no `needs { std.sys.* }`, `std.sys.Fs`, `std.sys.Clock`, `std.sys.Tty` or `std.time.wall_ns`. Edge cases from Phase 2 of the port plan are covered by tests.
