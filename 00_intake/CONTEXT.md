# 00_intake - capture Go parity targets

One job: turn the Go reference archive and plan into an exact, source-traced parity target list.

## Inputs
- Working (this run): [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO)

Do NOT load: `../src/`, `../fixtures/`, or images/demo GIFs inside [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO).

## Process
1. Read the Go sources in [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO).
2. Record every observable behaviour (keys, flags, caps, ordering, verdict parsing, stage summary) with its Go source file.
3. Keep Go as the golden reference; mark any behaviour to adapt or drop for Blood.

## Outputs
- `reference-port.md` -> `00_intake/`
- `check.md` -> `00_intake/` (first line `pass` or `fail: <why>`)

## Check
A person compares each section of `reference-port.md` against the named Go file in [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) and confirms every parity target and adaptation decision is traceable.
