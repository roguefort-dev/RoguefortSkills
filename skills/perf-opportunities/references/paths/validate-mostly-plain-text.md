# Validate mostly plain text

Problem: Test whether a text is valid UTF-8; most texts are plain ASCII.

Search words: unicode, state machine

## Versions

- **A**: one character after the other: a test of the first byte, then of those that must follow
- **B** `sqlite-111`: 16 bytes that are all below 128 are skipped with one test; otherwise one character is checked as in A
- **C** `sqlite-111`: the same with 8 bytes
- **D** `duckdb-105`: the whole text is asked first whether all bytes are below 128; if not, as A
- **E**: a state that is kept as a shift: a table gives a 64-bit word for each byte, which is shifted by the state
- **F** `h2o-009`: a table gives the class of each byte, a second one the next state for state and class
- **G** `h2o-009` + `sqlite-111`: the same, and 8 plain bytes are skipped
- **H**: the allowed range of each byte is looked up from the three bytes before it, 16 bytes at a time. Not on a processor without SSSE3.
- **I**: the same with 32 bytes at a time. Needs AVX2.
- **J** `simdjson-069`: three small tables, asked with the halves of the last and the present byte, give the possible errors; what remains after AND is an error; 32 bytes at a time. Needs AVX2.
- **K** `simdjson-068` + `simdjson-069`: the same, but a block of 64 bytes that are all below 128 is passed over. Needs AVX2.
- **L** `simdjson-068` + `simdutf-021`: as K, but while the text stays plain, 256 bytes are tested and passed over with one test. Needs AVX2.
- **M**: 64 bytes at a time: comparisons give bit masks of first and following bytes, which are shifted and compared. Needs AVX-512.

## Go straight to

- size: 1 to 256 bytes; hits: at most 1 character in 1,000 is not ASCII: **M**. Gain over A 6.9-8.6x, B 3.5-3.9x, C 3.2-5.1x, D 2.3-2.9x, E 7.5-8.9x, F 34-44x, G 3.2-4.6x, H 6.1-6.6x, I 4.5-5.1x, J 3.0-4.3x, K 2.9-3.4x, L 2.9-3.4x.
  - On a processor without AVX-512: **D** (`duckdb-105`). Gain over A 2.9-3.0x, B 1.48-1.55x, C 1.33-1.39x, E 3.1-3.3x, F 14-15x, G 1.32-1.38x, H 2.6-2.7x, I 1.87-1.97x, J 1.25-1.32x, K 1.21-1.28x, L 1.22-1.29x.
- size: 1 to 256 bytes; hits: 2 of 100 characters or more are not ASCII: **M**. Gain over A 3.6-8.2x, B 4.0-10x, C 3.2-11x, D 4.6-9.6x, E 2.5-4.1x, F 12-20x, G 4.0-18x, H 1.89-3.3x, I 1.45-2.4x, J 1.01-1.92x, K 1.09-1.76x, L 1.07-1.75x.
  - On a processor without AVX-512: **J** (`simdjson-069`). Gain over A 2.9-7.7x, B 3.3-9.8x, C 2.6-8.7x, D 3.7-8.8x, E 2.5x, F 11x, G 3.2-16x, H 2.0-2.1x, I 1.50-1.52x, K 1.11-1.17x, L 1.11-1.18x.
    - On a processor without AVX2: **H**. Gain over A 1.43-3.7x, B 1.59-4.8x, C 1.26-4.2x, D 1.81-4.3x, E 1.21-1.23x, F 5.5-5.6x, G 1.55-7.7x.
      - On a processor without SSSE3: **E**. Gain over A 1.16-3.1x, B 1.30-3.9x, C 1.03-3.5x, D 1.48-3.5x, F 4.5-4.6x, G 1.26-6.3x.
- size: 4 KB to 1 MB; hits: every text is plain from start to end:
  - Compiled for plain x86-64: **L** (`simdjson-068` + `simdutf-021`). Gain over A 27-31x, B 5.2-6.0x, C 6.9-8.0x, D 1.00-1.22x, E 35-39x, F 194-218x, G 6.9-8.0x, H 18-21x, I 11-13x, J 5.3-6.0x, K 0.98-1.09x, M 1.08-1.28x.
    - On a processor without AVX2: **D** (`duckdb-105`). Gain over A 26-27x, B 4.9-5.1x, C 6.6-6.8x, E 32-34x, F 179-194x, G 6.6-6.9x, H 17-18x.
  - Compiled with AVX-512 allowed: **D** (`duckdb-105`). Gain over A 28-31x, B 4.4-5.0x, C 11-12x, E 32-35x, F 198-218x, G 11-12x, H 16-18x, I 9.3-10x, J 4.6-5.1x, K 1.04-1.09x, L 0.99-1.01x, M 1.13-1.23x.
- size: 4 KB to 1 MB; hits: about 1 character in 1,000 is not ASCII: **L** (`simdjson-068` + `simdutf-021`). Gain over A 27-31x, B 3.6-6.1x, C 6.9-12x, D 7.4-29x, E 31-38x, F 190-215x, G 7.0-12x, H 16-20x, I 9.0-12x, J 4.5-5.8x, K 1.09-1.17x, M 1.18-1.30x.
  - On a processor without AVX2: **B** (`sqlite-111`). Gain over A 5.0-5.2x, C 1.32-1.34x, D 1.23-5.4x, E 6.3-6.5x, F 35-36x, G 1.32-1.33x, H 3.3-3.4x.
- size: 4 KB to 1 MB; hits: about 2 of 100 characters are not ASCII: **K** (`simdjson-068` + `simdjson-069`). Gain over A 9.0-11x, B 7.0-9.5x, C 5.9-10x, D 9.3-11x, E 7.9-8.6x, F 45-54x, G 6.9-12x, H 4.1-4.5x, I 2.4-2.7x, J 1.18-1.30x, L 1.04-1.09x, M 1.04-1.16x.
  - On a processor without AVX2: **H**. Gain over A 2.1-2.2x, B 1.56-2.3x, C 1.32-1.95x, D 2.1-2.2x, E 1.89-1.92x, F 11x, G 1.53-2.6x.
    - On a processor without SSSE3: **C** (`sqlite-111`). Gain over A 1.12-1.56x, B 1.18x, D 1.15-1.61x, E 0.98-1.44x, F 5.5-8.0x, G 1.16-1.31x.
- size: 4 KB to 1 MB; hits: 1 character in 10 or more is not ASCII: **J** (`simdjson-069`). Gain over A 11-54x, B 13-56x, C 13-60x, D 12-54x, E 6.5-6.9x, F 36-43x, G 35-93x, H 3.4-3.5x, I 1.98-2.1x, K 1.02-1.06x, L 1.02-1.05x, M 1.04-1.79x.
  - On a processor without AVX2: **H**. Gain over A 3.4-13x, B 4.0-15x, C 3.9-14x, D 3.4-13x, E 1.89-1.92x, F 11x, G 10-25x.
    - On a processor without SSSE3: **E**. Gain over A 1.76-7.0x, B 2.1-7.7x, C 2.0-7.5x, D 1.79-7.0x, F 5.6-5.7x, G 5.4-13x.
- Anything else: **D** (`duckdb-105`), the best over all measured cases without special needs. Gain over A 0.79-31x. Slower than A in "2% two-byte, 1 to 256 bytes, ns per text" (compiled for plain x86-64).

## Notes

- See the path `utf-8-test-of-a-text-column` if the texts lie one behind the other in one block.
- See the path `utf-8-bytes-to-the-narrowest-text` if the text is decoded as well.
- See the path `clusters-of-a-text` if the text is cut into what a reader sees as letters.
- See the path `column-in-16-bit-units` if places in the text are counted in units of 16 bits.
- See the path `display-width-of-a-text` if the width of the text on a screen is wanted.
- Tested against the standard library of Rust with all pairs of two bytes at several places and with 60,000 random texts, many of them damaged.
- H to M say only that there is an error, not where. If the place is wanted, run A on a text that was found wrong.
- D loses everything with the first character outside ASCII. Nearly every x86-64 processor has the SSSE3 that H needs, but a compiler must be told to use it.
- Texts of up to 256 bytes: which of J, K and L is fastest changed between the runs. M also needs the byte permutation of AVX-512 (VBMI).
- A pause of the plain test after a hit (`simdutf-022`), from 4 KB on: it gained at most 4 of 100 where 1 character in 10 or more is not ASCII, and cost 15 to 90 of 100 on plainer text.
