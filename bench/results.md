# Benchmark results

Go ICMMon against this port, on 29 December 2026.

- **Machine:** Intel Core i7-3770 (4 threads, 2012), 4 GB RAM, Gentoo Linux 6.18.
- **`go`:** [ICMMon-GO](https://github.com/rh1gmus/ICMMon-GO) at commit `8f37a59`, Go 1.27.4, built with `-trimpath -ldflags '-s -w'`.
- **`blood`:** this repository, Blood 0.0.25, `blood build icmmon.cli.main -o ./icmmon`.
- **Method:** `bench/bench.py` runs both in the same 120x36 pseudo-terminal with the same flags (`--follow`) and files, five rounds per folder with the order flipped each round. "To screen" is timed until the text has been drawn, not until the program noticed. Figures are medians.

Run it yourself:

```bash
python3 bench/bench.py go=/path/to/icmmon-go blood=./icmmon
```

How to read it:

- **File write to screen has a floor of 150 ms.** Both programs wait that long for a burst of writes to settle. What is left above 150 ms is the program's own work.
- **Keypress in Go** depends on where the key lands between its screen refreshes, so its median moves around (2.7 to 18 ms here).
- **Size:** the Go binary is stripped. A plain `go build` makes it about 16 MB.
- CPU comes from the kernel's 10 ms clock ticks, added up over ten writes or ten seconds, so the smallest figures are coarse.

## Results

### Binary

| | go | blood |
| --- | ---: | ---: |
| Size, MB | 11.7 | 2.2 |
| Run `--version` and exit, ms | 60.4 | 1.0 |

### 100 files in 2 folders

| | go | blood |
| --- | ---: | ---: |
| First paint, ms | 80.0 | 3.4 |
| File write to screen, ms | 171 | 151 |
| CPU per write, ms | 12.0 | 1.0 |
| Keypress to screen, ms | 18.0 | 0.6 |
| Memory at rest, MB | 22.0 | 4.4 |
| Memory after 10 writes, MB | 22.3 | 4.4 |
| CPU at rest, % of one core | 1.0 | 0.1 |

### 20,000 files in 400 folders

| | go | blood |
| --- | ---: | ---: |
| First paint, ms | 196 | 64.1 |
| File write to screen, ms | 255 | 156 |
| CPU per write, ms | 120 | 6.0 |
| Keypress to screen, ms | 2.7 | 0.6 |
| Memory at rest, MB | 53.9 | 26.6 |
| Memory after 10 writes, MB | 70.9 | 26.6 |
| CPU at rest, % of one core | 0.9 | 0.1 |

### 20,000 files in 10,000 folders

| | go | blood |
| --- | ---: | ---: |
| First paint, ms | 511 | 190 |
| File write to screen, ms | 421 | 159 |
| CPU per write, ms | 291 | 9.0 |
| Keypress to screen, ms | 2.9 | 0.5 |
| Memory at rest, MB | 57.5 | 37.6 |
| Memory after 10 writes, MB | 92.4 | 37.6 |
| CPU at rest, % of one core | 0.9 | 0.0 |

### One 1 MB Markdown file

| | go | blood |
| --- | ---: | ---: |
| Start to rendered page, ms | 8709 | 139 |
