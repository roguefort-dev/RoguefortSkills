# Distinct values per group

Problem: Count the distinct values of each group.

## Versions

- **A**: a hash set for each group
- **B** `datafusion-102`: one set of (group, value) pairs and a counter for each group
- **C** `datafusion-020`: first the different pairs (group, value), then the pairs of each group counted; one thread
- **D** `datafusion-020`: the same on several threads. Needs several free threads.
- **E**: a bitmap for each group. Not if the range of the values is not known, or large. Takes more memory.
- **F** `tantivy-073`: a hash set that turns into a bitmap when it is dense. Not if the range of the values is not known, or large.
- **G** `rocksdb-004`: the pairs collected in an array and sorted once

## Go straight to

- size: thousands of groups or more: **D** (`datafusion-020`). Gain over A 1.64-8.7x, B 1.62-3.0x, C 1.92-3.4x, E 3.1-4.6x, F 1.75-8.6x, G 1.38-1.86x.
  - On one thread: **G** (`rocksdb-004`). Gain over A 0.93-5.5x, B 0.91-1.89x, C 1.05-2.0x, E 2.2-2.5x, F 0.97-5.5x.
- size: up to about 100 groups; hits: many different values, or a single group: **E**. Gain over A 2.3-27x, B 1.68-23x, C 1.71-28x, D 1.15-11x, F 1.38-6.4x, G 6.7-24x.
  - If the range of the values is not known, or large: **D** (`datafusion-020`). Gain over A 1.33-2.5x, B 1.12-2.2x, C 1.14-2.6x, G 1.35-5.8x.
    - On one thread: **B** (`datafusion-102`). Gain over A 0.98-1.62x, C 1.01-1.20x, G 0.63-5.0x. Slower than G in "100 groups, values below 65536" (compiled with AVX-512).
- size: about 100 groups; hits: few different values: **D** (`datafusion-020`). Gain over A 1.08-1.34x, B 1.66-1.94x, C 1.63-1.79x, E 5.0-5.6x, F 1.12-1.57x, G 5.2-6.5x.
  - On one thread: **A**. Gain over B 1.45-1.53x, C 1.34-1.51x, E 3.7-5.1x, F 1.03-1.17x, G 4.8x.
- Anything else: **B** (`datafusion-102`), the best over all measured cases without special needs.

## Notes

- One bitmap for each group takes far more memory than the sets when there are thousands of groups; one set of pairs takes about as much as the sets.
- B, C, D and G pack group and value into one 64-bit word; wider values need a pair as key.
