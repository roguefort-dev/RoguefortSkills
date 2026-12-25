# Find substring

Problem: Find the first place of a short text in a longer one.

Search words: memmem, strstr, boyer-moore, two-way

## Versions

- **A**: the needle is compared at every position. Not if somebody could choose texts that match nearly everywhere.
- **B** `nginx-014` + `duckdb-018`: a vector search for the first byte; the needle is compared at each hit. Not if somebody could choose texts that match nearly everywhere.
- **C** `memchr-001`: a vector search for places where the first two bytes fit. Not if somebody could choose texts that match nearly everywhere.
- **D** `memchr-001`: the same with the first and the last byte. Not if somebody could choose texts that match nearly everywhere.
- **E** `memchr-001` + `memchr-002`: the same with the two bytes that are rarest in a fixed table of frequencies. Not if somebody could choose texts that match nearly everywhere.
- **F** `memchr-005`: the needle is split at a critical place; the right part is compared first, then the left one
- **G** `memchr-006`: a 64-bit set of the bytes of the needle; if the last byte of the window is not in it, a jump over the whole window. Not if somebody could choose texts that match nearly everywhere.
- **H** `postgresql-021`: a table with 256 entries tells for the last byte of the window how far to go on. Not if somebody could choose texts that match nearly everywhere.
- **I** `memchr-008`: a rolling hash of the window, with doubling; the needle is compared if the hashes are equal. Not if somebody could choose texts that match nearly everywhere.
- **J** `memchr-009`: one bit of a word for each position of the needle, moved on with each byte of the text; needles above 63 bytes as in B. Not if somebody could choose texts that match nearly everywhere.
- **K**: the search of the standard library
- **L** `duckdb-018`: as in B, but a needle of up to 8 bytes is compared as one masked word. Not if somebody could choose texts that match nearly everywhere.
- **M** `memchr-006`: last byte first; if the byte behind the window is not in the set of the needle, a jump over it. Not if somebody could choose texts that match nearly everywhere.
- **N** `memchr-001` + `memchr-002` + `memchr-005`: the two bytes that are rarest in the needle itself; after a number of false hits, on as in F
- **O** `memchr-001` + `memchr-002` + `memchr-005`: the same, but the second byte is only tested if the first one hits
- **P** `memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`: two bytes by the table of frequencies as in E; after a number of false hits, on as in F

## Go straight to

- size: texts of about 24 bytes, a needle of 2 bytes; shape: ordinary text: **M** (`memchr-006`). Gain over A 3.9-4.1x, B 1.74-4.0x, C 1.63-4.3x, D 1.55-4.4x, E 1.54-4.0x, F 1.68-2.2x, G 1.11-1.13x, H 2.2-3.3x, I 1.13-1.20x, J 1.81-1.84x, K 1.30-1.50x, L 3.2-3.3x, N 2.2-4.5x, O 2.3-4.5x, P 1.59-4.0x.
  - If somebody could choose texts that match nearly everywhere: **K**. Gain over F 1.29-1.48x, N 1.45-3.5x, O 1.51-3.5x, P 1.06-3.1x.
- size: texts of about 24 bytes, longer needles; shape: ordinary text: The build with AVX-512 takes registers of 32 bytes, so the vector searches never reach their loop in such a text and only compare place by place; with 16 bytes they do.
  - Compiled for plain x86-64: **C** (`memchr-001`). Gain over A 5.1x, B 2.3x, D 1.06x, E 2.1x, F 8.4x, G 3.1x, H 3.4x, I 2.1x, J 3.9x, K 7.3x, L 1.98x, M 2.9x, N 3.2x, O 4.5x, P 2.1x.
    - If somebody could choose texts that match nearly everywhere: **P** (`memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`). Gain over F 3.9x, K 3.4x, N 1.52x, O 2.1x.
  - Compiled with AVX-512 allowed: **L** (`duckdb-018`). Gain over A 3.5x, B 3.6x, C 4.0x, D 4.0x, E 4.4x, F 5.4x, G 2.2x, H 1.71x, I 1.44x, J 2.7x, K 4.9x, M 1.99x, N 5.4x, O 5.4x, P 4.4x.
    - If somebody could choose texts that match nearly everywhere: **P** (`memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`). Gain over F 1.23x, K 1.12x, N 1.23x, O 1.23x.
- size: texts of about 256 bytes, a needle of 2 bytes with a rare first one; shape: ordinary text: **L** (`duckdb-018`). Gain over A 12-13x, B 1.10-1.14x, C 1.01-1.84x, D 0.98-1.84x, E 0.99-1.75x, F 4.3-5.5x, G 2.5x, H 8.3x, I 3.4-3.6x, J 2.9-3.1x, K 2.3-2.6x, M 2.1-2.2x, N 1.25-1.96x, O 1.97-2.7x, P 1.13-1.75x.
  - If somebody could choose texts that match nearly everywhere: **P** (`memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`). Gain over F 2.5-4.9x, K 1.51-2.1x, N 1.11-1.12x, O 1.55-1.74x.
- size: texts of about 256 bytes, longer needles; shape: ordinary text: **C** (`memchr-001`). Gain over A 6.9-24x, B 1.20-5.1x, D 0.97-1.13x, E 1.03-2.3x, F 4.0-18x, G 2.2-5.8x, H 1.78-3.6x, I 1.99-7.1x, J 1.77-7.1x, K 2.4-9.4x, L 0.99-5.2x, M 2.2-4.9x, N 1.21-3.7x, O 1.57-6.6x, P 1.04-2.2x.
  - If somebody could choose texts that match nearly everywhere: **P** (`memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`). Gain over F 3.8-8.9x, K 2.3-4.5x, N 1.16-1.80x, O 1.52-3.1x.
- size: texts of about 256 bytes; shape: ordinary text, and the needle begins with two very common bytes: **P** (`memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`). Gain over A 7.8-14x, B 1.74-3.7x, C 1.50-1.74x, D 1.29-1.35x, E 0.92-1.00x, F 2.4-5.1x, G 2.2-3.8x, H 1.68-3.1x, I 1.56-3.1x, J 1.48-2.6x, K 1.82-3.2x, L 0.94-2.7x, M 2.1-3.5x, N 1.18-1.22x, O 1.51-1.86x.
- size: texts of 4 KB and more, a needle of 2 bytes; shape: ordinary text: **C** (`memchr-001`). Gain over A 55-138x, B 4.1-9.5x, D 1.06-1.51x, E 1.12-1.50x, F 19-45x, G 10-26x, H 36-89x, I 16-37x, J 12-30x, K 8.9-24x, L 3.2-8.2x, M 7.4-20x, N 1.17-1.50x, O 4.4-8.8x, P 1.12-2.0x.
  - If somebody could choose texts that match nearly everywhere: **N** (`memchr-001` + `memchr-002` + `memchr-005`). Gain over F 16-32x, K 6.3-17x, O 3.4-6.3x, P 0.96-1.34x.
- size: texts of 4 KB and more, longer needles; shape: ordinary text: **E** (`memchr-001` + `memchr-002`). Gain over A 35-81x, B 5.9-12x, C 1.06-2.1x, D 1.29-3.2x, F 18-44x, G 6.9-21x, H 3.3-16x, I 9.6-22x, J 7.3-18x, K 5.3-18x, L 4.9-11x, M 5.2-21x, N 1.09-2.1x, O 3.8-7.0x, P 0.99-1.29x.
  - If somebody could choose texts that match nearly everywhere: **P** (`memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`). Gain over F 15-44x, K 4.4-17x, N 0.85-2.1x, O 3.9-7.0x. Slower than N in "letters as in English, 1048576 bytes, needle of 32" (compiled for plain x86-64).
- shape: a text of only four letters, and the needle has a byte that is rare in it: **O** (`memchr-001` + `memchr-002` + `memchr-005`). Gain over A 55-111x, B 23-39x, C 13-18x, D 14-17x, E 1.13-1.29x, F 54-109x, G 34-123x, H 32-73x, I 17-31x, J 14-25x, K 38-112x, L 17-39x, M 50-149x, N 1.12-1.29x, P 1.11-1.71x.
- shape: a text of only four letters, and the needle has only these too: **P** (`memchr-001` + `memchr-002` + `memchr-004` + `memchr-005`). Gain over A 4.1-6.4x, B 1.69-2.2x, C 0.91-0.93x, D 0.95-0.97x, E 0.93-0.97x, F 4.3-6.3x, G 4.6-7.2x, H 1.96-3.7x, I 1.17-1.80x, J 0.93-1.43x, K 4.1-6.4x, L 1.09-2.1x, M 5.5-10x, N 0.99-1.14x, O 1.00-1.16x.
- shape: the text is nearly one byte only: **O** (`memchr-001` + `memchr-002` + `memchr-005`). Gain over A 33-104x, B 0.67-114x, C 0.63-111x, D 0.76-111x, E 0.83-6.7x, F 9.2-32x, G 37-110x, H 29-142x, I 11-102x, J 0.68-114x, K 8.9-32x, L 0.68-114x, M 15-198x, N 0.74-1.44x, P 0.82-6.7x. Slower than B in "all a, needle b and 199 a, 64K" (compiled with AVX-512), C in "all a, needle b and 199 a, 64K" (compiled with AVX-512), D in "all a, needle b and 199 a, 64K" (compiled with AVX-512), E in "all a, needle of 200 with a b inside, 64K" (compiled with AVX-512), J in "all a, needle b and 199 a, 64K" (compiled with AVX-512), L in "all a, needle b and 199 a, 64K" (compiled with AVX-512), N in "a b every 11 bytes, needle of 8 with two, 64K" (compiled with AVX-512), P in "all a, needle of 200 with a b inside, 64K" (compiled with AVX-512).
- Anything else: **N** (`memchr-001` + `memchr-002` + `memchr-005`), the best over all measured cases without special needs. Gain over A 0.64-98x. Slower than A in "letters as in English, 24 bytes, needle of 8" (compiled with AVX-512).

## Notes

- See the path `closing-tag-in-a-string` if you look for a fixed phrase in any case that begins with a rare sign.
- See the path `string-that-begins-with-a-run` if the string holds a run of equal bytes.
- See the path `start-of-a-pattern-of-classes` if each place of the pattern allows a class of bytes, not one byte.
- The time to prepare the needle is in the figures. If one needle is used for many texts, prepare it once.
- The table of frequencies for E and P was made from the kind of text that was searched. With other text the choice is worse, not wrong.
- Test for an empty needle first: most versions fail or never end with it.
- O is good only if the first byte that it looks for is rare in the text. In ordinary text it hits often and at random, and each such branch costs more than the second test.
