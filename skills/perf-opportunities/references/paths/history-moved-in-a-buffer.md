# History moved in a buffer

Problem: Keep the last W bytes of a stream in a buffer for a search for repeats, together with a table of positions.

Search words: sliding window, ring buffer, lz77, deflate, match finder

## Versions

- **A** `liquiddsp-023`: a buffer of two windows; when it is full, the last window moves to the front and the whole table is lowered
- **B** `zlibng-011`: the same with at least 32 KB, also for a small window
- **C** `zlibng-011`: the same with 64 KB
- **D**: a ring, positions that only grow, and a mask at each access; nothing is moved or lowered

## Go straight to

- size: a window of 256 bytes, a table of 32,768 places, streams of up to 60 KB: **C** (`zlibng-011`). Gain over A 1.33-2.1x, B 0.99-1.08x, D 1.13-1.18x.
- size: a window of 256 bytes, a table of 32,768 places, streams of 4 MB: **D**. Gain over A 1.81-2.7x, B 1.34-1.46x, C 1.35-1.38x.
- size: a window of 1 KB, a table of 32,768 places, streams of 1 MB or more: **D**. Gain over A 0.98-1.24x, B 1.14-1.28x, C 1.16-1.25x.
- size: a window of 4 KB or more, a table of 4,096 places, or short streams with a window of 1 KB: **A** (`liquiddsp-023`). Gain over B 0.95-1.15x, C 0.89-1.18x, D 0.98-1.23x. Slower than C in "60 KB stream, window of 1 KB, table of 32,768" (compiled for plain x86-64).
- Anything else: **A** (`liquiddsp-023`), the best over all measured cases without special needs.

## Notes

- The ring needs 32-bit positions, so a stream may have up to 4 GB, and 8 bytes repeated behind its end.
- Pointers into the buffer are no longer valid after a move.
