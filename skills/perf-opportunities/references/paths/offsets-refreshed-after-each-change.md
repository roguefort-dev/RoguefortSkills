# Offsets refreshed after each change

Problem: Blocks stand one behind the other; the offset of a block is the sum of the sizes before it. Sizes change, and offsets are read.

Search words: fenwick, dirty, invalidation

## Versions

- **A** `rocksdb-088`: all offsets are worked out again after each change
- **B** `rocksdb-053`: a change only sets a flag; after the batch all offsets are worked out once
- **C** `ares-077`: a change notes the lowest place that is out of date; a read brings the table up to date as far as it needs
- **D** `jemalloc-008`: only the offsets behind the changed block are worked out, and none if the size stays the same
- **E**: the sums stand in a tree (Fenwick tree); a change and a read each take a few steps. Not if something reads the offsets as a plain table.

## Go straight to

- rate: sizes change; size: about a hundred blocks; use: offsets are read only after all changes: **B** (`rocksdb-053`). Gain over A 2.5-25x, C 1.25-1.65x, D 1.67-16x, E 1.91-5.6x.
- rate: sizes change; size: about a hundred blocks; use: offsets are read between the changes: **C** (`ares-077`). Gain over A 1.38-6.4x, D 0.92-3.8x, E 1.24-1.69x.
- rate: sizes change; size: thousands of blocks or more; use: only some dozen offsets are read for each batch of changes: **E**. Gain over A 26-1514x, B 3.2-135x, C 3.2-153x, D 10-779x.
  - If something reads the offsets as a plain table: **C** (`ares-077`). Gain over A 3.2-51x, B 0.97-1.29x, D 1.37-26x.
- Anything else: **C** (`ares-077`), the best over all measured cases without special needs. Gain over A 1.38-51x.

## Notes

- B gives old offsets to a reader who comes before the end of the batch.
- If the steps leave all sizes as they are, A to D do the same work and any of them will do; E is slower, because each read takes a few steps.
- If nearly all offsets are read after each batch, B should win (not measured): it reads each with one load.
