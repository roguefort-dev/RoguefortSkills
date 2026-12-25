# Sort keys in a small range

Problem: Sort 64-bit time stamps that often lie close together.

Search words: radix sort, merge sort, timestamp, skip digits

## Versions

- **A**: a radix sort with 8 passes of one byte; each pass reads all stamps first to count
- **B** `tigerbeetle-005`: the same; one scan before counts for all passes
- **C** `tigerbeetle-005`: the same, and a pass in which all stamps have the same byte is left out
- **D** `questdb-001`: smallest and largest stamp are found; the smallest is subtracted, and only the bytes that the difference can use get a pass
- **E** `questdb-001` + `tigerbeetle-005`: the same with one scan that counts for these passes
- **F** `questdb-001` + `tigerbeetle-005`: the same, but the range is known before, for example from the file header. Not if smallest and largest stamp are not known before.
- **G**: the sort of the library
- **H** `duckdb-004` + `questdb-001` + `tigerbeetle-005`: as E, but if the range has no more values than there are stamps, each value is counted, and the stamps are written anew from the counts. Not if a record hangs on each stamp.

## Go straight to

- shape: all stamps within one hour: **E** (`questdb-001` + `tigerbeetle-005`). Gain over A 1.59-2.4x, B 1.46-1.98x, C 1.07-1.74x, D 1.03-1.27x, F 0.89-1.01x, G 1.14-2.8x, H 0.99-1.01x. Slower than F in "1000 stamps, one hour over a border" (compiled for plain x86-64).
- size: 1,000 stamps; shape: one stamp far away, or stamps over the whole range: **G**. Gain over A 1.34-1.51x, B 1.22-1.34x, C 1.14-1.30x, D 1.36-1.68x, E 1.17-1.44x, F 1.14-1.36x, H 1.17-1.45x.
- size: 65,000 stamps or more; shape: one stamp far away, or stamps over the whole range: **C** (`tigerbeetle-005`). Gain over A 1.08-1.27x, B 0.97-1.16x, D 1.10-1.32x, E 0.99-1.14x, F 0.99-1.07x, G 1.28-1.75x, H 0.99-1.14x.
- size: 1,000 stamps; shape: a quarter as many values as stamps, side by side: **F** (`questdb-001` + `tigerbeetle-005`). Gain over A 6.5-8.1x, B 5.9-7.3x, C 2.5-2.9x, D 1.12-1.32x, E 1.08-1.41x, G 4.9-5.7x, H 1.22-1.40x.
  - If smallest and largest stamp are not known before: **D** (`questdb-001`). Gain over A 5.0-7.2x, B 4.5-6.5x, C 1.92-2.6x, E 0.96-1.07x, G 3.7-5.1x, H 1.07-1.09x.
- size: 65,000 stamps or more; shape: a quarter as many values as stamps, side by side: **H** (`duckdb-004` + `questdb-001` + `tigerbeetle-005`). Gain over A 2.4-5.3x, B 2.3-5.0x, C 1.50-2.7x, D 1.42-1.68x, E 1.29-1.55x, F 1.18-1.51x, G 3.8-7.8x.
  - If a record hangs on each stamp:
    - Compiled for plain x86-64: **F** (`questdb-001` + `tigerbeetle-005`). Gain over A 2.1-3.2x, B 1.92-3.0x, C 1.27-1.64x, D 1.21-1.28x, E 1.11-1.19x, G 3.3-4.7x.
      - If smallest and largest stamp are not known before: **D** (`questdb-001`). Gain over A 1.70-2.5x, B 1.59-2.3x, C 1.05-1.28x, E 0.92-0.94x, G 2.7-3.7x.
    - Compiled with AVX-512 allowed: **E** (`questdb-001` + `tigerbeetle-005`). Gain over A 2.3-3.4x, B 1.92-3.2x, C 1.49-1.71x, D 1.09-1.14x, F 0.97-1.07x, G 3.4-5.0x.
- Anything else: **E** (`questdb-001` + `tigerbeetle-005`), the best over all measured cases without special needs. Gain over A 1.00-7.5x.

## Notes

- All versions but G need a second array of the same size.
- In F a stamp outside of the promised range gives a wrong order. Test for it if the range comes from a stranger.
- Compute the difference without a sign, else it overflows.
- All stamps equal: the difference is 0 and no pass is needed.
- H keeps its counters in the second array. It gives back equal numbers, not the same items, so nothing may hang on a stamp.
- G was the unstable sort of the library, the radix sorts keep the order of equal stamps. If a record hangs on each stamp, records with equal stamps may change places in G.
