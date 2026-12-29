# src/cli - command-line entry point and composition root

One job: parse flags/env into `Config`, wire `io` + `engine` + `tui`, and return the documented exit codes.

## Inputs
- Working (this run): `../../00_intake/reference-port.md` (flags, env defaults, exit codes parity targets)
- Reference (every run): `../../01_context/blood-capabilities.md` (Blood manifest/service wiring notes)

Do NOT load: `../tui/` internals or [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) assets.

## Process
1. Implement flag parsing for all parity flags: `--sort`, `--flat`, `--follow`, `--raw`, `--hidden`, `--ignore`, `--theme`, `--no-bg`, `--style`, `--poll`, `--hot`, `--no-session`, `--version`, plus positional root (at most one) and `ICMMON_THEME` default.
2. Validate values like Go: unknown sort/theme/style or extra positional -> stderr message, exit 2; runtime startup failure -> exit 1; `--theme list` and `--version` -> exit 0.
3. Be the only place that constructs live services (`std.sys.Host`, clock, watcher, terminal) and passes them to layers.
4. Keep `--no-session` and poll fallback wiring explicit.

## Outputs
- Entry package in `src/cli/` (manifest and tests added in Phase 1/4; tests in sibling `*_tests.blood`).

## Check
`blood check` and `blood test` pass once the package manifest exists; flag/exit-code tests cover valid defaults, invalid values, `--theme list`, `--version` and extra positional. An integration smoke run starts on `fixtures/sample-workspace` and exits 0 on `q`.
