# Results of uneven size to keep

Problem: Build many results of different sizes piece by piece; the caller keeps each one for a while.

Search words: string builder, shrink to fit, serializer, capacity

## Versions

- **A**: each result gets a new buffer with room for 1 KB, which becomes the result. Takes more memory.
- **B**: each result gets a new buffer without room, which grows as needed
- **C** `varnish-062`: one buffer is kept for building; each result is copied into memory of its exact size
- **D** `simdjson-034`: one buffer; it is handed over if it is more than half full, else the result is copied and the buffer kept

## Go straight to

- size: results of up to about 900 bytes: **A**. Gain over B 1.69-2.7x, C 1.06-1.16x, D 1.04-1.17x.
  - If memory is tight: **C** (`varnish-062`). Gain over B 1.47-2.5x, D 0.98-1.02x.
- size: results of 3 to 6 KB, or small ones with a large one now and then: **C** (`varnish-062`). Gain over A 1.00-1.04x, B 1.14-1.34x, D 1.02-1.03x.
- size: results of 100 KB or more: **C** (`varnish-062`). Gain over A 1.14-1.16x, B 1.16-1.19x, D 1.19-1.26x.
- size: any; use: the memory that the kept results hold counts (fewest bytes): **C** (`varnish-062`). Gain over A 1.49-99x, B 1.33-1.58x, D 0.97-1.59x.
- Anything else: **C** (`varnish-062`), the best over all measured cases without special needs. Gain over A 0.86-1.16x. Slower than A in "results of 1 to 20 bytes" (compiled for plain x86-64).

## Notes

- See the path `decode-to-scratch-buffer` if a result is used up before the next one is made.
- See the path `decoded-text-of-unknown-size` if one result is made and a limit for its size is known.
- The kept buffer stays as large as the largest result so far: give it back after an unusually large one.
- Several threads need a buffer each.
