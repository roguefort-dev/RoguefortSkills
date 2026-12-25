# Code parameter for residuals

Problem: Choose the parameter k of a Rice code (k low bits, the rest in unary) for each part of a block.

Search words: rice parameter, golomb, log2, mean, flac

## Versions

- **A**: the exact length is added up for each of the 15 values of k
- **B** `jolt-008`: one pass over the values adds up all 15 lengths
- **C** `ffmpeg-002`: one sum of the sizes of the values; from it 15 estimated lengths, the smallest wins. Not exact.
- **D** `ffmpeg-002`: the sum, then the count of values is doubled until it reaches the sum. Not exact.
- **E** `ffmpeg-002` + `netty-095`: the sum divided by the count, and the place of the highest bit of the quotient. Not exact.
- **F** `ffmpeg-002` + `netty-095` + `mimalloc-028`: the same with a stored reciprocal of 18 bits instead of the division. Not exact.
- **G** `ffmpeg-002` + `netty-095` + `mimalloc-028`: the same with a stored exact reciprocal of 64 bits. Not exact.
- **H** `ffmpeg-002`: twice the sum less half the count, divided by the count, then the logarithm. Not exact.
- **I** `ffmpeg-002`: the same, then the exact lengths of this k and its two neighbours. Not exact.

## Go straight to

- size: parts of about 16 values: **F** (`ffmpeg-002` + `netty-095` + `mimalloc-028`). Gain over A 11-14x, B 6.9-9.3x, C 2.9-4.4x, D 0.99-1.71x, E 1.01-1.17x, G 0.93-1.09x, H 1.04-1.28x, I 2.9-3.9x.
  - If the result must be exact: **B** (`jolt-008`). Gain over A 1.34-1.73x.
- size: parts of about 128 values or more: **D** (`ffmpeg-002`). Gain over A 16-24x, B 10-15x, C 1.03-2.6x, E 0.99-1.11x, F 0.96-1.06x, G 0.96-1.07x, H 0.99-1.17x, I 3.1-4.5x.
  - If the result must be exact: **B** (`jolt-008`). Gain over A 1.52-1.73x.
- Anything else: **B** (`jolt-008`), the best over all measured cases without special needs. Gain over A 1.34-1.73x.

## Notes

- See the path `code-parameter-from-a-known-sum` if the sum of each part is there already.
- See the path `slot-of-a-size-known-late` if a remainder is wanted, not the logarithm of a mean.
- For the last bits take I: in the parts measured here it found the best k every time.
- The sum needs 64 bits, or a proof that it fits into 32.
- G is exact as long as the sum times the count stays below 2^64. A part with one value needs its own way there: its reciprocal does not fit into 64 bits.
- All versions stop at k = 14. Values of more than 16 bits need a higher limit.
- Not exactly the same result: within the size: C to I can choose a k that needs a few more bits; every k can be read back.
