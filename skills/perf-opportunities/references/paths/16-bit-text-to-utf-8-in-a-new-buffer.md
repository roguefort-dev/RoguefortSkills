# 16 bit text to utf 8 in a new buffer

Problem: Turn 16-bit text into UTF-8 in a new buffer of the right size.

Search words: utf-16, transcode, ascii, surrogate

## Versions

- **A**: the bytes are appended to a growing buffer, which is cut to size at the end
- **B** `duckdb-084`: the length is counted character by character, then written once
- **C** `duckdb-084` + `fmt-007`: the length is counted with vectors, then written character by character
- **D** `duckdb-084` + `fmt-007`: the same, the counting loop is left to the compiler
- **E** `duckdb-084` + `fmt-007` + `capnp-035`: counted with vectors; four units at a time are written while all are ASCII
- **F** `duckdb-084` + `fmt-007` + `capnp-035` + `v8-087`: as E, but vectors write up to the first unit that is not ASCII, if the first and last are ASCII
- **G** `duckdb-084` + `fmt-007` + `capnp-035` + `v8-087` + `rocksdb-073`: as F; up to 32 units are written on the stack and copied, without counting
- **H** `capnp-035` + `v8-087`: room for the worst case of 3 bytes a unit, written as in F, then cut to size. Takes more memory.
- **I** `simdutf-006` + `capnp-035` + `v8-087`: parts of 256 units are written as in F into a buffer on the stack and appended
- **J** `varnish-054` + `capnp-035` + `v8-087`: written as in F into the free rest of an arena, which then takes the length. Not if the result must have a buffer of its own.

## Go straight to

- size: about 5 to 25 characters: **J** (`varnish-054` + `capnp-035` + `v8-087`). Gain over A 4.3-28x, B 1.53-9.5x, C 1.53-9.5x, D 1.51-10x, E 1.70-9.6x, F 1.68-9.6x, G 1.51-8.9x, H 1.60-18x, I 1.51-20x.
  - If the result must have a buffer of its own: **B** (`duckdb-084`). Gain over A 1.92-3.8x, C 0.81-1.04x, D 0.76-1.09x, E 0.85-1.12x, F 0.85-1.12x, G 0.75-1.02x, H 0.93-1.87x, I 0.75-2.2x. Slower than C in "Russian, about 25 units" (compiled for plain x86-64), D in "Russian, about 25 units" (compiled for plain x86-64), E in "Russian, about 25 units" (compiled for plain x86-64), F in "Russian, about 25 units" (compiled for plain x86-64), G in "Russian, about 25 units" (compiled for plain x86-64), I in "Russian, about 25 units" (compiled for plain x86-64).
- size: 200 characters or more; hits: all or nearly all ASCII: **J** (`varnish-054` + `capnp-035` + `v8-087`). Gain over A 23-41x, B 7.1-22x, C 6.9-20x, D 6.6-15x, E 5.2-15x, F 3.6-9.3x, G 3.2-9.3x, H 1.06-11x, I 1.97-4.7x.
  - If the result must have a buffer of its own: **I** (`simdutf-006` + `capnp-035` + `v8-087`). Gain over A 7.0-18x, B 2.1-10x, C 2.1-10x, D 2.0-7.0x, E 1.57-7.4x, F 1.10-4.7x, G 0.97-4.7x, H 0.52-2.4x. Slower than H in "one accent near the end, about 100000 units" (compiled with AVX-512).
- size: 200 characters or more; hits: accents, other scripts or emoji all over the text: **D** (`duckdb-084` + `fmt-007`). Gain over A 1.54-3.1x, B 1.03-1.70x, C 0.98-1.31x, E 1.17-1.72x, F 1.18-1.46x, G 1.15-1.45x, H 0.91-1.43x, I 0.97-1.46x, J 0.80-1.24x. Slower than J in "French, about 200 units" (compiled for plain x86-64).
- Anything else: **D** (`duckdb-084` + `fmt-007`), the best over all measured cases without special needs. Gain over A 1.54-3.7x.

## Notes

- See the path `utf-8-to-utf-16-on-windows` if the way is from UTF-8 to 16-bit text.
- The text must be valid: a first half of a pair at the very end would be read past the end. Test it before, or put in the replacement character.
- The parts of I must not cut a pair in two. J needs free room for 3 bytes a unit in the arena before it writes.
