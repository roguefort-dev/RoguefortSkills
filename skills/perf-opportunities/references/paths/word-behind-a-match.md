# Word behind a match

Problem: In a compressor find the length of a match and load the four bytes behind it, at which the search goes on.

Search words: match length, lz77, ctz, xor, snappy

## Versions

- **A**: after the length is known it is asked again whether the match is short, and the word behind it is loaded
- **B** `snappy-019`: the function that finds the length also returns whether it left through the exit for short matches; each exit goes on with its own writer
- **C** `snappy-019` + `snappy-035`: the same, and the next bytes are taken from two words that were loaded for the comparison, with a double shift
- **D** `snappy-019` + `snappy-035`: the same with a choice between the words that is left to the compiler
- **E** `snappy-019` + `snappy-035` + `zstd-081`: the same with the choice pinned to a conditional move
- **F** `snappy-019` + `snappy-035`: the same with the choice pinned to a branch

## Go straight to

- shape: text, records, long runs, short periods or short matches in a row: **A**. Gain over B 0.90-1.01x, C 0.90-1.00x, D 0.92-1.07x, E 0.89-1.08x, F 0.91-1.03x. Slower than B in "long runs, ns per KB" (compiled with AVX-512), C in "short matches in a row, ns per KB" (compiled with AVX-512), E in "short matches in a row, ns per KB" (compiled with AVX-512).

## Notes

- See the path `length-of-a-match` if the two places are still compared byte by byte, or matches are long.
- The time is that of the whole compressor. No form changed it by much more than a tenth, and most of the gain lies in the case with short matches directly behind each other.
- The longer loads read up to 8 bytes behind the match. Keep a margin at the end of the input.
