# Is the text plain ascii

Problem: Tell whether a text holds only bytes below 128.

Search words: validate, swar, high bit, utf-8

## Versions

- **A**: a test and a branch for each byte
- **B**: all bytes joined with OR in a simple loop, one test at the end
- **C** `scylladb-057`: two chains of 64-bit words joined with OR, the last bytes one by one, one test at the end
- **D** `scylladb-057`: the same two chains, the end read with words that overlap
- **E** `scylladb-057`: the same for each block of 4 KB, with a test after each block
- **F** `sqlite-111`: a 64-bit word at a time, left at the first other byte
- **G** `duckdb-115` + `scylladb-057`: a vector of 16 bytes at a time, left at the first other byte; texts below 16 bytes with two words that overlap
- **H** `memchr-021` + `duckdb-115`: four vectors joined for each test, the rest vector by vector; short texts like G
- **I**: the function of the standard library

## Go straight to

- size: up to 16 bytes; shape: nearly all texts are plain: **G** (`duckdb-115` + `scylladb-057`). Gain over A 1.46-2.2x, B 1.65-2.0x, C 1.66-2.1x, D 1.15-1.34x, E 1.30-1.88x, F 1.11-2.2x, H 1.02-1.11x, I 1.22-2.1x.
- size: up to 16 bytes; shape: most texts have another byte near the start: **A**. Gain over B 2.3-6.1x, C 2.1-6.2x, D 1.71-4.2x, E 1.57-5.4x, F 1.43-2.9x, G 1.28-3.6x, H 1.43-3.7x, I 1.28-3.0x.
- size: about 130 bytes; shape: nearly all texts are plain: **I**. Gain over A 12-16x, B 1.05-1.49x, C 1.22-1.65x, D 1.05-1.55x, E 1.54-1.80x, F 1.81-2.5x, G 1.31-1.50x, H 0.93-1.08x.
- size: thousands of bytes or more; shape: nearly all texts are plain: **C** (`scylladb-057`). Gain over A 22-32x, B 0.95-1.14x, D 0.99-1.09x, E 1.00-1.15x, F 2.0-2.7x, G 1.90-2.5x, H 0.95-1.33x, I 0.95-1.33x.
- size: about 130 bytes or more; shape: most texts have another byte near the start: **I**. Gain over A 0.97-1.96x, B 1.51-24x, C 1.73-21x, D 1.49-21x, E 1.82-21x, F 0.97-1.36x, G 0.85-1.02x, H 0.99-1.25x. Slower than G in "129 bytes, other byte at the start" (compiled for plain x86-64).
- Anything else: **I**, the best over all measured cases without special needs. Gain over A 0.33-28x. Slower than A in "1 to 16 bytes, other byte at the start" (compiled with AVX-512).

## Notes

- See the path `utf-8-bytes-to-the-narrowest-text` if the text is decoded from UTF-8 as well.
- See the path `validate-mostly-plain-text` if other characters are allowed, but must be valid UTF-8.
- B, C and D read the whole text even if the first byte already decides.
