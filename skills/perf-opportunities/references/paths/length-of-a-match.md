# Length of a match

Problem: Find how many bytes two places of a buffer have in common.

Search words: match length, common prefix, xor, trailing zeros, lz77

## Versions

- **A**: byte after byte
- **B** `zstd-084`: words of 8 bytes; the trailing zeros of the first XOR that is not zero give the place
- **C** `zstd-084` + `lz4-028`: the first word is compared before the loop, with a branch of its own
- **D** `zstd-084` + `lz4-028` + `snappy-012`: the same; once 8 bytes agree, the lines 64 bytes ahead are prefetched
- **E** `zstd-084` + `lz4-028`: the same, but the prefetch comes always and before the first word
- **F** `zstd-084` + `lz4-028`: after the first word, 16 bytes at a time with a vector compare

## Go straight to

- size: most matches shorter than 16 bytes: **C** (`zstd-084` + `lz4-028`). Gain over A 2.2-8.8x, B 1.01-1.42x, D 0.95-1.02x, E 0.99-1.12x, F 1.00-1.27x.
- size: matches of about 40 bytes or more: **F** (`zstd-084` + `lz4-028`). Gain over A 2.2-9.9x, B 0.97-1.53x, C 1.02-1.50x, D 1.03-1.55x, E 1.04-1.54x.
- Anything else: **F** (`zstd-084` + `lz4-028`), the best over all measured cases without special needs. Gain over A 1.97-9.9x.

## Notes

- See the path `word-behind-a-match` if the length is found already with one word at a time, and only the load of the next four bytes is left.
- The last bytes before the end of the buffer need a loop of their own.
- On a big-endian processor the leading zeros of the XOR give the place, not the trailing ones.
