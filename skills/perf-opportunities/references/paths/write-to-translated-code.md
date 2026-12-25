# Write to translated code

Problem: When a program writes into memory that also holds its code, throw away the translated blocks that are wrong now.

Search words: self-modifying code, smc, page protection, invalidation

## Versions

- **A**: all translated blocks of the page of 4 KB are thrown away
- **B**: a write to any page with code throws away all translated blocks of the program
- **C** `ares-049`: the page is cut into slices of 256 bytes; only the blocks of the slice go
- **D** `melonds-155`: a bitmap has a bit for each 512 bytes that hold translated code; a write to other places is ignored
- **E** `melonds-155` + `dolphin-115`: the same, and only blocks go that contain the bytes written
- **F** `melonds-155` + `dolphin-115`: the same, and a write that does not change the bytes is ignored

## Go straight to

- hits: no write comes near code: **A**. Gain over B 1.00-1.08x, C 1.02-1.13x, D 1.01-1.07x, E 1.01-1.08x, F 1.02-1.17x.
- hits: 1 write in 20 goes into a page with code; rate: a block runs after every 10 writes: **F** (`melonds-155` + `dolphin-115`). Gain over A 2.2-2.3x, B 2.5-2.6x, C 1.27-1.80x, D 1.57-1.83x, E 0.99-1.43x.
- hits: 1 write in 20 goes into a page with code, nearly always beside the code; rate: a block runs after every 1,000 writes: **C** (`ares-049`). Gain over A 1.11-1.18x, B 1.88-2.1x, D 1.08-1.21x, E 1.14-1.30x, F 1.17-1.31x.
- hits: 1 write in 20 goes into code, and 9 of 10 of them change nothing; rate: a block runs after every 1,000 writes: **F** (`melonds-155` + `dolphin-115`). Gain over A 1.15-1.30x, B 2.1-2.5x, C 1.13-1.29x, D 1.21-1.39x, E 1.66-1.92x.
- Anything else: **F** (`melonds-155` + `dolphin-115`), the best over all measured cases without special needs. Gain over A 0.85-2.3x. Slower than A in "no write near code, a block run per 1000 events, ns per event" (compiled for plain x86-64).

## Notes

- The protection of pages by the system was replaced by a test of a table at each write, so the cost of its faults is not in the times.
- F reads the old bytes before each write to code.
