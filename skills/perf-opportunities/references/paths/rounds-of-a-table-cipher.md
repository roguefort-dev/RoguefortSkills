# Rounds of a table cipher

Problem: Encrypt blocks with a cipher whose rounds replace bytes through a table and then mix the columns, such as AES.

Search words: gf(2^8)

## Versions

- **A**: byte by byte: 16 loads from a table of 256 bytes, then doublings in the field for each byte. Its time depends on the input: not for secrets.
- **B** `ffmpeg-109` + `dolphin-307`: the same loads, but the four bytes of a column are doubled together in one word. Its time depends on the input: not for secrets.
- **C** `zstd-067`: replacement and mixing are merged into four tables of 1 KB each. Its time depends on the input: not for secrets.
- **D** `zstd-067`: one such table of 1 KB, and rotations. Its time depends on the input: not for secrets.
- **E** `ffmpeg-109`: for each byte all 256 entries are read under a mask; the columns are mixed as words
- **F** `highway-024`: the replacement is computed with shuffles in tables of 16 entries that lie in registers
- **G** `envoy-103` + `h2o-073`: the instruction of the processor for a round. Not if the processor has no instruction for this cipher.

## Go straight to

- use: many blocks one after the other: **G** (`envoy-103` + `h2o-073`). Gain over A 6.2-8.0x, B 4.2-6.2x, C 2.2-4.5x, D 2.4-4.8x, E 34-55x, F 5.9-7.1x.
  - If the processor has no instruction for this cipher: **C** (`zstd-067`). Gain over A 1.38-3.6x, B 1.36-1.88x, D 1.05-1.08x, E 12-15x, F 1.57-2.6x.
    - If the input is secret: **F** (`highway-024`). Gain over E 5.8-7.7x.
- use: one or a few blocks after other work: **G** (`envoy-103` + `h2o-073`). Gain over A 1.21-3.0x, B 1.18-2.2x, C 1.14-1.96x, D 1.11-1.94x, E 2.4-14x, F 1.22-2.5x.
  - If the processor has no instruction for this cipher: **D** (`zstd-067`). Gain over A 1.04-2.1x, B 1.03-1.34x, C 1.01-1.05x, E 2.2-7.1x, F 1.04-1.62x.
    - If the input is secret: **F** (`highway-024`). Gain over E 2.0-5.6x.
- Anything else: **F** (`highway-024`), the best over all measured cases without special needs. Gain over A 0.88-1.37x. Slower than A in "tables in the cache" (compiled with AVX-512).

## Notes

- See the path `add-packed-pixels` if several small fields in one word are added, not mixed through tables.
- A to D read memory at places that depend on the key and the data, which others on the machine can learn through the cache. Use them for public data only.
- The times after other work contain that work, a walk over 64 KB, so the real factors are larger than those shown there.
- E and F need the byte shuffles and compares of SSSE3 and SSE4.1.
- Each block waited for the one before. A mode in which the blocks do not depend on each other lets the instruction work on several blocks at once.
- Compiled with AVX-512 allowed, the compiler may merge the table loads of B, C and D into gathers, which made them slower.
- Making the round keys was not timed. The program makes them through the table; with a secret key that must be avoided as well.
