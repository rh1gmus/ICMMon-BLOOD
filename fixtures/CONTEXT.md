# fixtures - sample ICM workspaces and expected outputs

One job: hold ported fixture workspaces and expected verdicts/diffs for headless parity tests.

## Inputs
- Working (this run): [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) (source folder examples/sample-workspace/)
- Reference (every run): `../00_intake/reference-port.md`

Do NOT load: images/GIFs from [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO), or `../src/` implementation files.

## Process
1. Port `examples/sample-workspace/` from [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) into `fixtures/sample-workspace/` preserving tree structure, contracts, checks and `_shared/`.
2. Add expected verdicts/diffs/stage summary cases derived from Go reference tests (`internal/icm`, `internal/tree`, `internal/session`, `internal/diff`, `internal/ui`).
3. Keep fixture files plain Markdown/text so headless tests can assert them without a TTY.

## Outputs
- `fixtures/sample-workspace/`; the expected verdicts, edits and diffs are asserted in `src/cli/fixture_tests.blood`.

## Check
Phase 5 headless tests run against the fixtures and match expected ICM verdicts, edit-list counts and diffs; `python -I _tools/links.py ../` still passes.

The sample matches the Go original except for one input path in `02_draft/CONTEXT.md`, which pointed a level too high there and is corrected here.
