# Values of one byte counted

Problem: Count how often each of the 256 values of a byte occurs in a list of keys.

Search words: radix sort, store forwarding, counting sort

## Versions

- **A**: one table of counters; one key after the other
- **B**: one table, and each update is an atomic addition
- **C** `haproxy-105`: the places of eight keys are worked out in a vector; then plain additions to one table, in order. Needs AVX2.
- **D** `zstd-119`: neighbouring keys count into four tables, which are added up at the end
- **E** `ispc-001`: the input is cut into eight parts, each with a table of its own; one key of each part in turn
- **F** `ispc-001`: the same, with gathers for keys and counters. Needs AVX2.

## Go straight to

- shape: the values are spread evenly: **A**. Gain over B 7.5-8.2x, C 1.48-1.59x, D 0.94-1.03x, E 1.02-1.78x, F 4.9-6.3x.
- shape: one value is frequent, or equal values stand together: **D** (`zstd-119`). Gain over A 1.72-2.8x, B 4.9-7.5x, C 2.1-2.7x, E 0.95-1.48x, F 3.4-5.3x.
- Anything else: **D** (`zstd-119`), the best over all measured cases without special needs. Gain over A 0.98-2.8x.

## Notes

- See the path `one-pass-of-a-byte-sort` if the keys are moved as well.
- See the path `counts-while-levels-are-written` if there are only a few different values.
- See the path `bytes-counted-into-uneven-bins` if a few bins of neighbouring values are wanted.
- The gain comes from equal neighbours: in one table each addition must wait for the one before.
- C to F take four or eight keys at a time. Count the rest of other lengths one by one.
