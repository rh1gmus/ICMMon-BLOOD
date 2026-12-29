# src/diff - line diff and edit aggregation (pure)

One job: compute unified line diffs, change counts and edit-list metadata from supplied text pairs, with zero I/O or clock access.

## Inputs
- Working (this run): `../../00_intake/reference-port.md` (diff/session parity targets)
- Reference (every run): `../../01_context/blood-capabilities.md` (Blood std text/bytes capabilities)

Do NOT load: `../io/`, `../tui/`, [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) assets, or other layers' contracts.

## Process
1. Define `EditRecord`, `DiffHunk`, line-op and result types; include `+N -M`, `(new)`, `(deleted)`, `NoDiff` and `×K` repeat-write counters as data.
2. Port line splitting: CRLF normalization, single trailing-newline handling, empty text = zero lines.
3. Port Myers line diff after common prefix/suffix trim, `MaxEdits=2000` approximate fallback, hunk grouping with 3 context lines and merging within `2*context`.
4. Port `Count` and edit-list aggregation (added/removed counts, binary/oversized metadata-only handling hooks); accept snapshot metadata as inputs where aggregation lives here.
5. Keep all logic independent of filesystem, networking and current time.

## Outputs
- Pure Blood package in `src/diff/` (manifest and tests added in Phase 1/2; tests in sibling `*_tests.blood`).

## Check
`blood check` and `blood test` pass once the package manifest exists; tests cover empty text, CRLF, no trailing newline, binary/oversized metadata, rename-like all-replace approx, and repeat-write counts. Sources contain no `needs { std.sys.* }`, `std.sys.Fs`, `std.sys.Clock` or `std.time.wall_ns`.
