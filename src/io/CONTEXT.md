# src/io - filesystem scanning, snapshots and watcher effects

One job: perform all filesystem, stat, snapshot-loading and change-watch effects, returning plain data to the engine.

## Inputs
- Working (this run): `../../00_intake/reference-port.md` (scan, ignore, caps, watch parity targets)
- Reference (every run): `../../01_context/blood-capabilities.md` (verified Fs/stat/watch packages and open items)

Do NOT load: `../tui/`, `../cli/`, or Go assets beyond the named reference contract.

## Process
1. Implement directory scanning with ignore list (same default names as Go), hidden toggle, 50,000 entry cap, symlink resolve-without-descend, folder `Latest`/`Total` rollups, contract presence and `check.md` verdict reads (bytes parsed via `src/icm/` pure parser).
2. Implement bounded snapshot loading: per-file 2 MiB and total 64 MiB caps; mark over-limit and binary files metadata-only; provide file preview loads up to 2 MiB with truncation metadata.
3. Implement change watching: OS event mode with 150 ms settle coalescing, polling mode with configurable interval and 2 s automatic fallback when events cannot initialize; skip ignored paths and watch newly created folders.
4. Bring a scan up to date in place from the paths the watcher names (`rescan`); fall back to a full `scan` when events were lost or the tree can't be trusted. Nodes below the root hold no full path: use `icmmon.icm.path_under`.
5. Keep all clock/time reads here (or in `src/cli/`), pass timestamps and snapshot values inward; no terminal escape emission here.

## Outputs
- Effectful Blood package in `src/io/` (manifest and tests added in Phase 1/3; tests in sibling `*_tests.blood`).

## Check
`blood check` and `blood test` pass once the package manifest exists; tests use `TempDir`/`MemFs`/`Clock.Test` for scan ignore/hidden/symlink/cap/eviction and polling fallback. No raw ANSI output is produced by this package.
