# Value limited in a loop

Problem: In a loop choose between two cheap numbers by a comparison, such as a value and its upper limit.

Search words: conditional move, min/max, mispredict, cmov

## Versions

- **A**: a branch: `if x > limit { x = limit }`
- **B** `simdjson-059`: a branch, where the number taken is the address of the next load
- **C** `zstd-081` + `duckstation-301`: a conditional move; the machine code was looked at to see that it is one
- **D** `duckdb-095`: both numbers are joined through a mask made from the comparison: `b ^ ((a ^ b) & mask)`
- **E**: four numbers at once with a vector comparison and a mask

## Go straight to

- use: each result stands for itself; hits: any share above the limit: **E**. Gain over A 2.6-32x, C 3.8-4.6x, D 5.3-5.8x.
- use: the result goes into the next round; hits: at most 1 in 100 above the limit: **A**. Gain over C 1.31-1.50x, D 1.75-2.5x.
- use: the result goes into the next round; hits: 1 in 10 to 1 in 2 above the limit: **C** (`zstd-081` + `duckstation-301`). Gain over A 1.26-3.9x, D 1.33-1.67x.
- use: the result is the address of the next load; hits: at most 1 in 10 above the limit: **B** (`simdjson-059`). Gain over C 1.31-1.33x, D 1.48-1.67x.
- use: the result is the address of the next load; hits: about half above the limit, at random: **C** (`zstd-081` + `duckstation-301`). Gain over B 1.35-1.49x, D 1.12-1.25x.
- Anything else: **C** (`zstd-081` + `duckstation-301`), the best over all measured cases without special needs. Gain over A 0.67-7.1x. Slower than A in "0% above the limit, result goes into the next round" (compiled with AVX-512).

## Notes

- See the path `values-under-one-of-two-rules` if the two sides are computations and not just two numbers.
- See the path `sums-limited-to-a-byte` if a sum is limited at both ends to the range of a byte.
- The program kept the branch by force. A compiler often makes a conditional move or a vector loop of the plain line by itself, and then nothing is left to gain. Look at the machine code of the loop before you compare.
- The numbers above the limit stood at random places.
- The version with vectors compared as signed numbers: values of 2^31 or more need another comparison.
