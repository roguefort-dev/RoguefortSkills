# Code parameter from a known sum

Problem: The sum of the sizes of the values of a part is known; choose the parameter k of a Rice code from it.

Search words: rice parameter, golomb, log2, mean

## Versions

- **A**: the count is doubled until it reaches the sum
- **B** `ffmpeg-002`: 15 estimated lengths, the smallest wins
- **C** `ffmpeg-002` + `netty-095`: the sum divided by the count, and the place of the highest bit of the quotient
- **D** `ffmpeg-002` + `netty-095` + `mimalloc-028`: the same with a stored reciprocal of 18 bits
- **E** `ffmpeg-002` + `netty-095` + `mimalloc-028`: the same with a stored exact reciprocal of 64 bits
- **F** `ffmpeg-002`: twice the sum less half the count, divided by the count, then the logarithm

## Go straight to

- size: any: **E** (`ffmpeg-002` + `netty-095` + `mimalloc-028`). Gain over A 2.8-3.1x, B 6.8-8.3x, C 1.59-1.64x, D 1.09x, F 1.68-1.83x.

## Notes

- See the path `code-parameter-for-residuals` if the sum has to be made first.
- See the path `slot-in-a-table-whose-size-is-a-prime` if the remainder is wanted to choose the bucket of a hash table.
- See the path `slot-of-a-size-known-late` if the remainder is wanted, not the quotient.
- C and E choose the same k as A. D can be one lower, B and F use another estimate.
- The reciprocal pays when many parts have the same count.
- E is exact as long as the sum times the count stays below 2^64. A part with one value needs its own way there: its reciprocal does not fit into 64 bits.
- Not exactly the same result: within the size: the versions can differ by one in k; every k can be read back.
