# Functions placed for the start

Problem: Choose the order in which the functions of a program lie in the file.

Search words: startup, page fault, hot cold, profile guided, link order

## Versions

- **A**: the order of the source files
- **B** `lmdb-028`: the rarely used parts of all functions lie in a section of their own
- **C** `lmdb-028`: whole functions that are rarely used lie apart, the rest as before
- **D** `clickhouse-054`: first the functions that run at the start, in the order of one trace. Not if no traces of real starts can be recorded for each release.
- **E** `clickhouse-054`: functions that run in the same ways of use lie together, from traces of all ways. Not if only one way of use was traced. Not if no traces of real starts can be recorded for each release.
- **F** `clickhouse-054` + `lmdb-028`: the order of D with the rare parts apart. Not if no traces of real starts can be recorded for each release.
- **G** `clickhouse-054` + `lmdb-028`: the order of E with the rare parts apart. Not if only one way of use was traced. Not if no traces of real starts can be recorded for each release.

## Go straight to

- use: pages read at a start that is like the one trace (fewest pages): **F** (`clickhouse-054` + `lmdb-028`). Gain over A 4.3x, B 3.4x, C 4.1x, D 1.40x, E 1.52x, G 1.11x.
  - If no traces of real starts can be recorded for each release: **B** (`lmdb-028`). Gain over A 1.25x, C 1.19x.
- use: pages read at starts that differ from the one trace (fewest pages): **G** (`clickhouse-054` + `lmdb-028`). Gain over A 3.8x, B 3.0x, C 3.6x, D 3.8x, E 1.33-1.34x, F 3.1x.
  - If only one way of use was traced: **B** (`lmdb-028`). Gain over A 1.24-1.25x, C 1.18-1.19x, D 1.26-1.27x, F 1.02-1.03x.
- use: cache misses of the later work, which runs as in the one trace (fewest lines): **F** (`clickhouse-054` + `lmdb-028`). Gain over A 1.57x, B 1.40x, C 1.54x, D 1.26x, E 1.32x, G 1.02x.
  - If no traces of real starts can be recorded for each release: **B** (`lmdb-028`). Gain over A 1.12x, C 1.10x.
- use: cache misses of the later work, which differs from the one trace (fewest lines): **G** (`clickhouse-054` + `lmdb-028`). Gain over A 1.21-1.25x, B 1.15-1.27x, C 1.16-1.32x, D 1.22-1.31x, E 1.09-1.16x, F 1.14-1.29x.
  - If only one way of use was traced: **B** (`lmdb-028`). Gain over A 0.98-1.07x, C 0.99-1.04x, D 1.03-1.05x, F 0.98-1.01x.

## Notes

- Counted model, no times; the mean over 100 random programs. In a single program the cache misses of the later work depend mostly on chance, so count them for your own before you choose an order for them. The pages read at the start do not.
