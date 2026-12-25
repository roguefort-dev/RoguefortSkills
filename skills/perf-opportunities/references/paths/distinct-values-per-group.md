# Distinct values per group

Problem: Count the distinct values of each group.

Search words: cardinality, group by

## Versions

- **A**: a hash set for each group
- **B** `datafusion-102`: one set of (group, value) pairs and a counter for each group
- **C** `datafusion-020`: first the different pairs (group, value), then the pairs of each group counted; one thread
- **D** `datafusion-020`: the same on several threads. Needs several free threads.
- **E**: a bitmap for each group. Not if the range of the values is not known, or large. Takes more memory.
- **F** `tantivy-073`: a hash set that turns into a bitmap when it is dense. Not if the range of the values is not known, or large.
- **G** `rocksdb-004`: the pairs collected in an array and sorted once

## Go straight to

- size: thousands of groups or more: **D** (`datafusion-020`). Gain over A 1.65-4.5x, B 1.60-2.5x, C 1.86-3.0x, E 3.3-4.4x, F 1.72-4.6x, G 1.44-1.84x.
  - On one thread: **G** (`rocksdb-004`). Gain over A 0.91-2.8x, B 0.89-1.53x, C 1.03-1.87x, E 2.2-2.4x, F 0.95-2.8x. Slower than B in "10000 groups, values below 50" (compiled for plain x86-64).
- size: up to about 100 groups; hits: many different values, or a single group: **E**. Gain over A 2.8-25x, B 1.68-23x, C 1.72-28x, D 1.59-12x, F 1.38-6.4x, G 8.4-24x.
  - If the range of the values is not known, or large: **D** (`datafusion-020`). Gain over A 1.38-2.3x, B 1.06-2.1x, C 1.08-2.5x, G 1.32-5.4x.
    - On one thread: **B** (`datafusion-102`). Gain over A 0.95-1.64x, C 1.02-1.25x, G 0.67-5.0x. Slower than G in "100 groups, values below 65536" (compiled with AVX-512).
- size: about 100 groups; hits: few different values: **A**. Gain over B 1.50-1.56x, C 1.50-1.55x, D 0.93-1.02x, E 5.2x, F 1.04-1.15x, G 4.9x.
- Anything else: **B** (`datafusion-102`), the best over all measured cases without special needs. Gain over A 0.64-1.83x. Slower than A in "100 groups, values below 50" (compiled with AVX-512).

## Notes

- One bitmap for each group takes far more memory than the sets when there are thousands of groups; one set of pairs takes about as much as the sets.
- B, C, D and G pack group and value into one 64-bit word; wider values need a pair as key.
