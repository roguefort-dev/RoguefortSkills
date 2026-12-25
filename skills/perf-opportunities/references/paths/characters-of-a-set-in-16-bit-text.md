# Characters of a set in 16 bit text

Problem: Find the next character that belongs to a small fixed set (ASCII) in text of 16-bit units.

Search words: strpbrk, swar, memchr, find first

## Versions

- **A**: each character is compared with every wanted value in turn
- **B**: a table of 128 marks
- **C** `fmt-032`: a constant bitmap, tested with a shift and a mask
- **D** `haproxy-086`: four characters in one 64-bit word, a zero test for each wanted value
- **E**: 8 lanes of 16 bits, one comparison for each wanted value
- **F** `simdutf-055`: two vectors packed to 16 bytes, one comparison for each wanted value; the rest one by one
- **G** `simdutf-055` + `ffmpeg-171`: the same, the rest with one more vector that ends at the end of the text
- **H** `simdjson-037` + `simdutf-055`: packed bytes looked up in two tables of 16 entries by their halves; the rest one by one
- **I** `simdjson-037` + `simdutf-055` + `ffmpeg-171`: the same, the rest with one more vector that ends at the end of the text
- **J** `simdjson-037` + `simdutf-055` + `memchr-021` + `ffmpeg-171`: the same, two vectors for each test
- **K** `vectorscan-012`: a searcher that looks at the set once and chooses comparisons, a range test or the two tables, called through a pointer
- **L** `sqlite-110`: only for one character or one range: a subtraction and one unsigned comparison for each character
- **M** `sqlite-110` + `simdutf-055` + `ffmpeg-171`: only for one character or one range: the range test on packed bytes

## Go straight to

- shape: one character or one range (digits); size: texts of a few characters: **L** (`sqlite-110`). Gain over A 1.01-5.6x, B 1.18-1.26x, C 1.26-1.70x, D 1.18-2.4x, E 1.51-2.5x, F 1.46-2.5x, G 1.76-2.9x, H 1.28-1.54x, I 1.31-1.61x, J 1.50-1.70x, K 1.67-2.0x, M 1.34-1.57x.
- shape: one character or one range (digits); size: texts of about 30 characters or more: **M** (`sqlite-110` + `simdutf-055` + `ffmpeg-171`). Gain over A 1.58-38x, B 1.73-10x, C 1.65-13x, D 1.70-15x, E 1.02-5.2x, F 0.94-4.8x, G 0.96-4.5x, H 1.14-4.1x, I 1.00-1.56x, J 1.07-1.53x, K 0.96-2.2x, L 1.46-5.5x.
- shape: several separate characters; size: texts of a few characters: **B**. Gain over A 1.78-5.3x, C 1.02-1.39x, D 1.41-2.3x, E 1.31-2.4x, F 1.23-2.3x, G 1.61-2.6x, H 0.84-1.32x, I 0.92-1.43x, J 1.20-1.42x, K 0.96-1.41x. Slower than H in "five, 5 units, hit every 200, other script" (compiled with AVX-512).
- shape: several separate characters; size: texts of about 30 characters or more: **K** (`vectorscan-012`). Gain over A 1.84-37x, B 1.32-7.6x, C 1.27-9.5x, D 1.87-15x, E 1.41-4.6x, F 1.08-3.7x, G 1.03-3.7x, H 0.95-3.1x, I 0.73-1.10x, J 0.75-1.10x. Slower than I in "five, 30 units, hit every 200" (compiled with AVX-512), J in "five, 30 units, hit every 200, other script" (compiled with AVX-512).
- Anything else: **K** (`vectorscan-012`), the best over all measured cases without special needs. Gain over A 0.53-37x. Slower than A in "one, 5 units, hit every 6" (compiled for plain x86-64).

## Notes

- See the path `end-of-a-name-in-source-text` if the end of a name in byte text is wanted.
- See the path `first-byte-of-a-class` if the text has bytes.
- See the path `values-of-letters-in-a-secret-text` if each letter is to become a number and the text is secret.
- The two tables of 16 entries need SSSE3.
- Packing turns units from 0x8000 up into 0, so the packed versions must not search for the character 0.
