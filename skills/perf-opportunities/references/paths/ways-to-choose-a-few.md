# Ways to choose a few

Problem: Compute the number of ways to choose k of n things, also if it does not fit a word.

Search words: binomial, factorial, pascal triangle, saturating

## Versions

- **A**: long numbers from the first step on: times n - i, divided by i + 1
- **B** `ffmpeg-129`: a small table says for each k up to which n all products fit a 64-bit word; up to there the loop uses words, else as in A
- **C** `ffmpeg-129` + `fmt-054`: the same, but each division is a shift and a product with a stored inverse
- **D** `ffmpeg-129` + `fmt-054`: up to n = 67 three products from two tables, the odd parts of the factorials and their inverses, and one shift; above that as in B
- **E** `ffmpeg-129`: a table with all results up to n = 67; above that as in B

## Go straight to

- size: n up to 67: **E** (`ffmpeg-129`). Gain over A 107-233x, B 4.2-20x, C 4.0-16x, D 1.01-1.24x.
- size: n up to 200, k up to 10: **C** (`ffmpeg-129` + `fmt-054`). Gain over A 31-36x, B 1.62-1.66x, D 1.27-1.33x, E 1.27-1.31x.
- size: n up to 2,000, any k: **A**. Gain over B 1.00-1.01x, C 1.02x, D 1.00x, E 1.00x.
- Anything else: **E** (`ffmpeg-129`), the best over all measured cases without special needs. Gain over A 1.00-233x.

## Notes

- The table of E has 37 KB; it was read again and again here. The tables of D have about 1 KB.
- Up to 67 every result fits a word. With n up to 2,000 nearly all results need long numbers, and no version gains.
