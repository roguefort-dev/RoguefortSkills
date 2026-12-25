# Locks side by side

Problem: Threads use small locks or counters that stand in one array.

Search words: false sharing, cache line, striped, alignment

## Versions

- **A**: the entries stand side by side, several in one cache line
- **B** `rocksdb-162`: each entry is aligned to 64 bytes. Takes more memory.
- **C** `rocksdb-162`: each entry is aligned to 128 bytes. Takes more memory.
- **D** `mimalloc-049`: entries stay small; the index is multiplied by an odd number, modulo the length of the array; here one more than the number of entries in a cache line

## Go straight to

- threads: one; use: takes locks or counts: **A**. Gain over B 0.97-1.90x, C 1.00-1.71x, D 0.92-1.16x.
- threads: 4 to 8, each with an entry of its own: **D** (`mimalloc-049`). Gain over A 12-65x, B 0.88-1.13x, C 0.98-1.17x. Slower than B in "4 threads, each counts in its own entry" (compiled for plain x86-64).
- threads: 4 to 8; size: random entries out of about 64: **C** (`rocksdb-162`). Gain over A 3.0-3.4x, B 1.00-1.06x, D 2.9-3.1x.
  - If memory is tight: **A**. Gain over D 0.92-0.97x.
- threads: 4 to 8; size: random entries out of thousands: **C** (`rocksdb-162`). Gain over A 1.43-1.84x, B 1.05-1.16x, D 1.26-1.63x.
  - If memory is tight: **D** (`mimalloc-049`). Gain over A 1.11-1.22x.
- threads: one; use: reads all entries in order: **A**. Gain over B 1.06-4.8x, C 1.00-5.3x, D 2.4-4.0x.
- Anything else: **D** (`mimalloc-049`), the best over all measured cases without special needs. Gain over A 0.25-65x. Slower than A in "one thread reads 65536 entries in order" (compiled with AVX-512).

## Notes

- See the path `unrelated-data-under-one-lock` if one lock guards several things that have nothing to do with each other.
- See the path `ring-beside-words-of-another-thread` if a ring of slots stands beside words that others write, and only its two ends are in danger.
- See the path `gap-between-the-two-ends-of-a-ring` if each thread needs the words of the other side at every step.
- The odd number must bring neighbouring indexes into different cache lines, for all indexes that are in use at once. One more than the number of entries in a line does this for the first indexes. Another number can fail: with 37 and 64 entries of 8 bytes the first and the eighth index share a line, and D loses most of its gain with 8 threads.
- The length of the array in D must be a power of two, else two indexes can get the same place. With few entries the array needs empty places (at least 64 entries of 8 bytes here), and then D takes as much memory as B.
