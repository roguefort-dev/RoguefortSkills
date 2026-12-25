# Short text in each object

Problem: Each of many objects holds a text of its own, mostly a short one.

Search words: small string, sso, inline storage, memory footprint

## Versions

- **A**: pointer, length and capacity (24 bytes), a block of its own for each text
- **B** `folly-091` + `abseil-095`: the same 24 bytes hold a text of up to 23 bytes themselves; the last byte says which form it is
- **C** `duckdb-060`: 16 bytes: a length, then up to 12 bytes of text, or the first 4 bytes and a pointer
- **D** `folly-091`: 16 bytes: up to 15 bytes of text and a byte with the length, or a pointer and a length
- **E** `folly-091` + `dragonfly-116`: the same, and texts of 16 and 17 ASCII characters are packed to seven bits each
- **F** `duckdb-064`: 8 bytes: up to 7 bytes of text and the length, or a pointer to a block with length and text
- **G** `duckdb-064`: 8 bytes: up to 8 bytes of text, or place and length in one buffer that all texts share. Not if texts are freed or changed one by one.

## Go straight to

- use: making and freeing texts counts; size: half or more of the texts up to 23 bytes: **G** (`duckdb-064`). Gain over A 4.1-10x, B 0.94-5.0x, C 2.8-7.3x, D 2.2-6.6x, E 1.72-6.8x, F 3.3-10x.
  - If texts are freed or changed one by one: **B** (`folly-091` + `abseil-095`). Gain over A 1.32-5.6x, C 1.07-3.7x, D 1.11-2.6x, E 1.08-2.5x, F 1.16-5.4x.
- use: making and freeing texts counts; size: all texts longer than 23 bytes: **G** (`duckdb-064`). Gain over A 8.1-9.4x, B 8.3-9.5x, C 7.7-9.9x, D 7.8-9.7x, E 7.9-10x, F 7.2-9.9x.
  - If texts are freed or changed one by one: **A**. Gain over B 0.99-1.03x, C 0.96-1.05x, D 0.95-1.06x, E 0.98-1.09x, F 0.89-1.05x. Slower than F in "build and free, 1000000 texts of 24..60" (compiled for plain x86-64).
- use: only the lengths are read:
  - Compiled for plain x86-64: **C** (`duckdb-060`). Gain over A 1.31-2.1x, B 1.94-14x, D 1.92-2.8x, E 1.98-2.8x, F 2.0-14x, G 1.66-15x.
  - Compiled with AVX-512 allowed: **G** (`duckdb-064`). Gain over A 1.34-4.8x, B 2.7-4.8x, C 0.62-3.3x, D 1.78-3.2x, E 1.79-3.2x, F 3.3-32x. Slower than C in "length, 1000 texts of 0..47" (compiled with AVX-512).
    - If texts are freed or changed one by one: **C** (`duckdb-060`). Gain over A 1.42-2.2x, B 1.42-4.4x, D 0.93-2.9x, E 0.94-2.9x, F 3.9-10x.
- use: the characters are read; size: up to about 50,000 texts: **A**. Gain over B 1.01-5.0x, C 0.88-4.7x, D 0.92-4.2x, E 1.12-4.8x, F 0.82-3.7x, G 0.57-4.4x. Slower than C in "one character, 1000 texts of 24..60" (compiled with AVX-512), F in "one character, 50000 texts of 24..60" (compiled with AVX-512), G in "one character, 50000 texts of 24..60" (compiled for plain x86-64).
- use: the characters are read; size: about a million texts, all up to 23 bytes: **B** (`folly-091` + `abseil-095`). Gain over A 0.98-3.1x, C 1.03-4.3x, D 1.01-3.3x, E 1.10-3.6x, F 1.38-4.0x, G 0.95-3.2x.
- use: the characters are read; size: about a million texts, half or more of them longer than 23 bytes: **G** (`duckdb-064`). Gain over A 0.97-3.4x, B 1.00-4.4x, C 0.91-3.4x, D 1.08-5.1x, E 1.14-5.4x, F 1.26-4.6x.
  - If texts are freed or changed one by one: **A**. Gain over B 0.87-1.66x, C 0.92-1.40x, D 0.89-1.62x, E 0.94-1.83x, F 0.88-1.47x. Slower than B in "whole text, random order, 1000000 texts of 0..47" (compiled for plain x86-64), D in "whole text, random order, 1000000 texts of 0..47" (compiled for plain x86-64), F in "one character, 1000000 texts of 0..47" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `order-of-short-texts` if the texts are compared for their order.
- See the path `equality-of-short-texts` if the texts are compared for equality.
- See the path `mostly-tiny-sets` if each object owns a set of small numbers.
- C, D and E make each object 8 bytes smaller, F and G 16 bytes, and texts that fit inside need no block.
- A text inside the object moves with it: a pointer to its characters is void when the object moves, in G also when the shared buffer grows.
- E has to unpack a packed text before anything can point to its characters.
- A and B end each text with a zero byte and keep a capacity; C to G do neither: C functions need a copy, and a text that grows gets a new block each time.
- C and F hold texts of up to 4 GB, G a buffer of up to 4 GB.
