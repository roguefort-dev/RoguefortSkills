# Distinct values per group

Problem: Count the distinct values of each group.

## Versions

- **A**: a hash set for each group
- **B** `datafusion-102`: one set of (group, value) pairs and a counter for each group
- **C** `datafusion-020`: first group by the pair, then count the pairs of each group; one thread
- **D** `datafusion-020`: the same on several threads
- **E**: a bitmap for each group
- **F** `tantivy-073`: a hash set that turns into a bitmap when it is dense
- **G** `rocksdb-004`: the pairs collected in an array and sorted once

## Go straight to

- many groups, several threads free: **D** (`datafusion-020`). Faster than A 1.64-8.8x, B 1.62-3.0x, C 1.92-3.4x, E 3.1-4.6x, F 1.75-8.6x, G 1.38-1.86x.
- many groups, one thread: **G** (`rocksdb-004`). Faster than A 0.93-5.5x, B 0.91-1.89x, C 1.05-2.0x, E 2.2-2.5x, F 0.97-5.5x.
- up to about 100 groups, values of a known range with many in use: **E** (as described above). Faster than A 2.3-27x, B 1.68-23x, C 1.71-28x, D 1.15-11x, F 1.38-6.4x, G 6.7-24x.
- 100 groups with few values each, one thread: **A** (as described above). Faster than B 1.45-1.53x, C 1.34-1.51x, E 3.7-5.1x, F 1.03-1.17x, G 4.8x.

## Notes

- Bitmaps take 8 to 98x the memory of the sets with thousands of groups; one set of pairs takes about as much as the sets.
