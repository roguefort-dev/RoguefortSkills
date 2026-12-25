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

## Go straight to

- shape: all stamps within one hour:
  - Compiled for plain x86-64: **F** (`questdb-001` + `tigerbeetle-005`). Gain over A 1.70-2.1x, B 1.53-1.80x, C 1.15-1.53x, D 1.18-1.28x, E 1.08-1.15x, G 1.36-2.6x.
    - If smallest and largest stamp are not known before: **D** (`questdb-001`). Gain over A 1.41-1.64x, B 1.30-1.48x, C 0.97-1.28x, E 0.89-0.96x, G 1.14-2.2x. Slower than E in "65536 stamps, one hour" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **E** (`questdb-001` + `tigerbeetle-005`). Gain over A 1.73-2.3x, B 1.59-1.98x, C 1.18-1.74x, D 1.04-1.11x, F 0.98-0.99x, G 1.47-2.8x.
- size: 1,000 stamps; shape: one stamp far away, or stamps over the whole range: **G**. Gain over A 1.31-1.61x, B 1.25-1.39x, C 1.14-1.40x, D 1.38-1.68x, E 1.18-1.56x, F 1.14-1.45x.
- size: 65,000 stamps or more; shape: one stamp far away, or stamps over the whole range: **C** (`tigerbeetle-005`). Gain over A 1.07-1.27x, B 0.97-1.17x, D 1.09-1.32x, E 0.98-1.16x, F 0.98-1.06x, G 1.27-1.75x.
- Anything else: **E** (`questdb-001` + `tigerbeetle-005`), the best over all measured cases without special needs. Gain over A 0.92-2.3x.

## Notes

- All versions but G need a second array of the same size.
- In F a stamp outside of the promised range gives a wrong order. Test for it if the range comes from a stranger.
- Compute the difference without a sign, else it overflows.
- All stamps equal: the difference is 0 and no pass is needed.
