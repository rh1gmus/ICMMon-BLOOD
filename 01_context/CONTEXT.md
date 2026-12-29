# 01_context - verify Blood toolchain and capabilities

One job: record what Blood 0.0.25 provides for terminal, filesystem, diff and testing work so later layers do not assume missing APIs.

## Inputs
- Reference (every run): `../00_intake/reference-port.md`

Do NOT load: `../src/` implementations or the Go archive; this note describes Blood capabilities only.

## Process
1. Run `blood --version` and inspect `blood guide list`, `blood guide std`, `blood guide ui`, `blood guide testing`, `blood guide packages`, `blood guide effects`, `blood guide traps`.
2. Verify filesystem/clock/stat symbols with `blood map --sig` in a temporary package when a signature is uncertain.
3. Record confirmed APIs, packages still needing `blood pkg add`, and platform gaps as risks for Phase 1.

## Outputs
- `blood-capabilities.md` -> `01_context/`
- `check.md` -> `01_context/` (first line `pass` or `fail: <why>`)

## Check
Re-run `blood --version` plus the listed `blood guide` commands and confirm the observations in `blood-capabilities.md` still hold.
