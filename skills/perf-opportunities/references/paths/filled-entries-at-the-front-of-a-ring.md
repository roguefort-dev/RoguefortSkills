# Filled entries at the front of a ring

Problem: Take up to 32 filled entries from the front of a ring; a mark in each entry says whether it is filled, and the first unfilled one ends the group.

Search words: descriptor ring, rx burst, ctz, polling

## Versions

- **A**: one entry after the other: test its mark, copy it, go on
- **B**: the marks are counted one by one, then the entries are copied in a second loop
- **C** `dpdk-125`: 8 marks are made into bits, the ones in front are counted, and so many entries are copied
- **D** `dpdk-125` + `haproxy-034`: the same, but the mark of the first entry is tested before anything else
- **E** `dpdk-125`: 8 marks are made into bits and counted, and always all 8 entries are copied. Not if the output has no room for whole groups of 8, or nothing may be written behind the last entry.
- **F** `dpdk-125` + `haproxy-034`: the same behind a test of the first mark. Not if the output has no room for whole groups of 8, or nothing may be written behind the last entry.

## Go straight to

- hits: nearly always nothing there: **A**. Gain over B 1.15-1.18x, C 3.1-3.9x, D 1.28-1.43x, E 4.2-4.3x, F 1.32-1.35x.
- hits: 1 to 8 entries: **E** (`dpdk-125`). Gain over A 1.25-1.26x, B 1.39-1.43x, C 1.72-2.5x, D 1.67-2.5x, F 0.95-0.99x.
  - If the output has no room for whole groups of 8, or nothing may be written behind the last entry: **A**. Gain over B 1.10-1.14x, C 1.36-1.99x, D 1.32-1.97x.
- hits: 32 entries or more: **A**. Gain over B 1.18-1.26x, C 1.32-2.2x, D 1.34-2.1x, E 1.06-1.21x, F 1.07-1.19x.
- hits: nothing, a few or 32 in random turns: **A**. Gain over B 1.10-1.12x, C 1.35-1.98x, D 1.26-1.80x, E 1.10-1.11x, F 1.12-1.15x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Read the entries only after their marks: B to F need a fence between the two steps. On x86 it costs nothing but keeps the compiler from changing the order; processors with a weaker order were not measured.
- In E and F the numbers behind the count are garbage: use only as many as were counted. They are read while the other side may still write them, so a language with rules against data races needs atomic loads there.
- Entries of 16 bytes in a ring of 32 KB that lay in the first cache, without a device or a second thread. The bits were made in a plain loop; vector instructions written for it were not tested.
