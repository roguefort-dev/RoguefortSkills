# Weights from average differences

Problem: Turn sums of squared differences over n pixels into weights: each sum is divided by n, the remainder is dropped, and the weight is an exponential of this whole average.

Search words: non-local means, denoise, multiply-high

## Versions

- **A**: a division of whole numbers and an exponential for each sum
- **B** `redis-111`: a division, and a table with the weight of every whole average. Not if n or the curve changes for each few sums.
- **C** `redis-111` + `mimalloc-028` + `mgba-157`: the same table; the place is the sum times 2^32 / n, rounded up, in 64 bits, then a shift by 32. Not if n or the curve changes for each few sums.
- **D** `redis-111` + `liquiddsp-036`: the same table; the place is the sum as a 64-bit float times 1 / n, plus a small number. Not if n or the curve changes for each few sums.
- **E** `redis-111` + `opencv-075`: the sum is only shifted, by the next power of two not below n; the table is made for this other scale. Not exact. Not if n or the curve changes for each few sums.

## Go straight to

- size: any: **E** (`redis-111` + `opencv-075`). Gain over A 15-19x, B 3.9-4.5x, C 0.99-1.26x, D 1.35-1.96x.
  - If the result must be exact: **C** (`redis-111` + `mimalloc-028` + `mgba-157`). Gain over A 14-17x, B 3.2-4.5x, D 1.09-1.98x.
    - If n or the curve changes for each few sums: **A**.

## Notes

- See the path `divide-by-one-run-time-number` if the averages themselves are wanted.
- See the path `tone-curve-on-small-integers` if the values need no division before the table.
- See the path `quantise-by-one-run-time-step` if signed 16-bit numbers are divided and the quotients are the result.
- The tables were made before the clock started. They have one entry for each possible average, here 65,026 of 16 bits, or fewer in E.
- C is right for every n up to 257 as long as no average is above 65,025. For a larger n test the largest sums, as was done for 441.
- If n is a power of two, a shift gives the exact average, and E has no error.
- E: sums that lie close together share an entry, so the curve must be smooth. The mean error was below 1 thousandth of the largest weight.
- Not exactly the same result: within about 3 thousandths of the largest weight in E with the curves measured, more with a steeper one; the others give the same.
