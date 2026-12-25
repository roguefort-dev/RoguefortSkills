# Positions of true bytes

Problem: Write down the positions of all true bytes in an array of flags.

Search words: set bits, selection vector, movemask, boolean mask

## Versions

- **A**: a branch for each byte
- **B** `duckdb-095`: the true flags are counted first; then the position is always stored, and the place moves on by the flag
- **C** `duckdb-095`: the same without counting, with one spare place at the end of the output
- **D** `redis-130`: 4 bytes at a time are compared with zero; the first true byte is found by counting zero bits, and the search starts again behind it
- **E** `redis-130`: the same with 8 bytes
- **F** `redis-130`: 8 bytes at a time; the word is kept, and its true bytes are taken off one after the other
- **G** `simdjson-067`: 64 bytes become a mask of 64 bits, whose set bits are taken off one after the other. Needs AVX2.
- **H** `simdjson-067` + `polars-116`: the same, but a mask with all bits set is written as one block. Needs AVX2.
- **I** `simdjson-067` + `croaring-066`: a table gives the positions for each 8 bits of the mask, and 8 places are always stored. Needs AVX2.
- **J** `croaring-066`: the positions of 16 flags at a time are pressed together by one instruction, and 16 places are always stored. Needs AVX-512.

## Go straight to

- hits: about one flag in a thousand is true: **G** (`simdjson-067`). Gain over A 17-28x, B 28-35x, C 16-27x, D 7.1-12x, E 3.7-6.0x, F 2.3-4.2x, H 1.10-1.16x, I 1.38-2.2x, J 3.1-7.3x.
  - On a processor without AVX2: **F** (`redis-130`). Gain over A 7.3x, B 12x, C 6.8x, D 3.0x, E 1.57x.
- hits: about one flag in a hundred is true, spread evenly: **J** (`croaring-066`). Gain over A 5.4-7.3x, B 6.1-8.1x, C 4.5-4.8x, D 2.8-3.1x, E 1.92-2.1x, F 1.43-2.0x, G 1.03-1.95x, H 1.02-1.81x, I 1.94-2.4x.
  - On a processor without AVX-512: **G** (`simdjson-067`). Gain over A 3.0-6.7x, B 4.3-7.7x, C 2.5-4.4x, D 1.56-2.9x, E 1.08-2.0x, F 1.06-1.73x, H 0.96-1.00x, I 1.27-2.0x.
    - On a processor without AVX2: **F** (`redis-130`). Gain over A 2.8-3.8x, B 4.1-4.4x, C 2.3-2.6x, D 1.47-1.67x, E 1.01-1.15x.
- hits: one flag in ten or more is true, spread evenly: **J** (`croaring-066`). Gain over A 4.7-54x, B 1.92-8.0x, C 1.36-4.7x, D 3.9-33x, E 3.2-34x, F 2.7-16x, G 1.49-9.1x, H 1.51-6.5x, I 1.00-1.77x.
  - On a processor without AVX-512: **I** (`simdjson-067` + `croaring-066`). Gain over A 4.3-30x, B 2.1-4.6x, C 1.29-2.7x, D 3.3-21x, E 3.2-21x, F 2.6-8.9x, G 1.24-5.7x, H 1.26-3.7x.
    - On a processor without AVX2: **C** (`duckdb-095`). Gain over A 2.1-12x, B 1.59-1.74x, D 2.6-7.9x, E 2.4-7.9x, F 2.0-3.4x.
- hits: true flags stand in runs of hundreds: **H** (`simdjson-067` + `polars-116`). Gain over A 8.7-17x, B 8.9-21x, C 6.1-17x, D 9.5-27x, E 6.9-25x, F 2.7-6.7x, G 1.94-6.9x, I 1.03-1.44x, J 1.35-7.4x.
  - On a processor without AVX2: **F** (`redis-130`). Gain over A 1.30-4.5x, B 1.57-7.1x, C 0.91-4.3x, D 3.6x, E 2.6-3.6x.
- Anything else: **F** (`redis-130`), the best over all measured cases without special needs. Gain over A 0.90-7.3x. Slower than A in "100000 flags, 99% true" (compiled for plain x86-64).

## Notes

- See the path `positions-of-matching-slots` if there are no flags yet: the test of a row or of a slot is part of the loop.
- See the path `one-record-for-each-set-bit` if the flags are already bits in a word.
- See the path `changed-places-of-a-small-board` if the places are the squares of a small board.
- See the path `true-bytes-counted` if only the number of true bytes is wanted.
- If the number of true flags is known in front, as after a filter that counts, version B saves its first pass.
- The flags must be 0 or 1: versions that add the flag to the place go wrong with any other value.
- Room behind the list is needed: 1 place for the third version, up to 8 for the table, up to 16 for the pressed positions.
