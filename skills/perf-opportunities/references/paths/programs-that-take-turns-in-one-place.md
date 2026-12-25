# Programs that take turns in one place

Problem: Small programs are loaded into the same memory one after the other; keep their translated code.

Search words: code cache, overlay, self-modifying, content hash

## Versions

- **A**: the translation stands under its address; each load throws it away
- **B** `flycast-083`: the hash of the memory is compared with that of the last translation; if it is the same, the translation stays. Not if two programs with the same 64-bit hash must never be mixed up.
- **C** `ares-048`: translations stand in a store under the hash of the program. Not if two programs with the same 64-bit hash must never be mixed up. Not if ever new programs come, so that a store without a limit would grow for ever.
- **D** `ares-048`: the same, and the program itself is kept and compared. Not if ever new programs come, so that a store without a limit would grow for ever.
- **E** `ares-048`: the store takes at most 64 translations and is emptied when it is full. Not if two programs with the same 64-bit hash must never be mixed up.
- **F** `melonds-091`: the last 8 translations that were thrown away are parked with their programs and searched by hash

## Go straight to

- shape: the same program is loaded again and again: **B** (`flycast-083`). Gain over A 9.6-10x, C 1.01-1.02x, D 1.18-1.19x, E 1.01-1.02x, F 1.20-1.21x.
  - If two programs with the same 64-bit hash must never be mixed up: **F** (`melonds-091`). Gain over A 7.9-8.5x, D 0.97-0.99x.
- shape: 4 programs take turns: **E** (`ares-048`). Gain over A 9.4-10x, B 10-11x, C 1.00x, D 1.18x, F 1.18x.
  - If two programs with the same 64-bit hash must never be mixed up: **F** (`melonds-091`). Gain over A 8.0-8.5x, D 1.00x.
- shape: 200 programs come in random order: **C** (`ares-048`). Gain over A 8.8-9.4x, B 9.6-10x, D 1.20-1.21x, E 8.2-8.7x, F 9.7-10x.
  - If two programs with the same 64-bit hash must never be mixed up: **D** (`ares-048`). Gain over A 7.3-7.8x, F 8.0-8.6x.
    - If ever new programs come, so that a store without a limit would grow for ever: **A**. Gain over F 1.10x.
- shape: every program is a new one, or one word changes at each load: **A**. Gain over B 1.08-1.10x, C 1.44-1.72x, D 1.77-2.1x, E 1.10-1.11x, F 1.13-1.15x.
- use: a translation is dear and their number counts (fewest translations): **D** (`ares-048`). Gain over A 1.00-1000x, B 1.00-250x, C 1.00x, E 1.00-4.2x, F 1.00-4.8x.
  - If ever new programs come, so that a store without a limit would grow for ever: **E** (`ares-048`). Gain over A 1.00-1000x, B 1.00-250x, F 1.00-1.16x.
    - If two programs with the same 64-bit hash must never be mixed up: **F** (`melonds-091`). Gain over A 1.00-1000x.
- Anything else: **F** (`melonds-091`), the best over all measured cases without special needs. Gain over A 0.87-8.5x. Slower than A in "one word changes each time, 256 loads from an empty store" (compiled with AVX-512).

## Notes

- See the path `links-between-blocks-after-each-pass` if the hash tells only whether the present code has changed.
- C and D keep a translation for each different program they have ever seen, 8 to 12 KB each here. E and F have a limit.
- The hash reads the whole program at each load. Here a translation took about ten times as long as the hash.
- If more programs take turns than the store can hold, it is of no use: E with 64 places and F with 8 were as slow as A with 200 programs.
- Not exactly the same result: within a clash of two hashes: B, C and E take a program with the same 64-bit hash for the same one.
