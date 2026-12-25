# Sum of floats

Problem: Add up a list of floats.

Search words: accumulator, reduction, pairwise

## Versions

- **A**: one sum, from the first to the last
- **B** `redis-116`: two sums, for even and odd places
- **C** `redis-116`: four sums in a plain loop
- **D** `astcenc-104`: always four sums, four numbers loaded at a time, a fixed order at the end
- **E** `astcenc-104`: always four sums, eight numbers loaded, added as two halves one after the other
- **F** `duckstation-233`: one vector of eight sums, folded at the end
- **G** `liquiddsp-058`: four vectors of eight sums, folded at the end; one vector below 32 numbers
- **H** `eigen-005`: halves down to 128 numbers, these one after the other
- **I** `eigen-005` + `liquiddsp-058`: halves down to 128 numbers, these in four vectors of sums
- **J** `eigen-005` + `liquiddsp-058`: halves down to 1,024 numbers, these in four vectors of sums
- **K**: one sum in 64-bit floats
- **L**: one sum, and the digits lost by each addition carried to the next (Kahan)
- **M**: the same in eight sums

## Go straight to

- size: up to about 16 numbers: **B** (`redis-116`). Gain over A 1.01-1.25x, C 1.10-1.93x, D 1.43-3.3x, E 1.16-3.7x, F 1.01-1.36x, G 1.10-1.46x, H 1.05-2.3x, I 1.02-1.54x, J 1.02-1.62x, K 1.36-1.86x, L 1.28-6.6x, M 1.28-1.47x.
- size: about 64 numbers: **F** (`duckstation-233`). Gain over A 4.5-6.0x, B 2.2-2.9x, C 3.5-4.9x, D 1.14-2.1x, E 1.14-2.2x, G 1.08-1.64x, H 4.6-6.7x, I 1.26-1.49x, J 1.17-1.49x, K 7.0-9.3x, L 35-46x, M 3.5-3.8x.
- size: 300 numbers or more: **G** (`liquiddsp-058`). Gain over A 12-24x, B 4.8-12x, C 3.8-6.1x, D 2.0-5.9x, E 2.0-5.9x, F 1.22-3.0x, H 6.2-13x, I 1.33-2.1x, J 0.91-1.31x, K 12-24x, L 54-95x, M 6.1-12x.
- size: thousands of numbers or more; use: the error counts more than the time (fewest billionths): **K**. Gain over A 38-841x, B 3.4-706x, C 3.4-375x, D 3.4-375x, E 3.4-375x, F 8.2-126x, G 1.41-93x, H 1.00-1.41x, I 1.00x, J 1.00-3.1x, L 1.00x, M 1.00-3.1x.
- Anything else: **G** (`liquiddsp-058`), the best over all measured cases without special needs. Gain over A 0.69-24x. Slower than A in "5 floats" (compiled for plain x86-64).

## Notes

- See the path `sum-of-whole-numbers-in-floats` if the floats hold whole numbers or may be rounded to them.
- See the path `sum-of-4-to-200-terms` if each term is worked out in the loop and the sums are short.
- See the path `stamps-for-a-whole-column` if every element of a column is changed and noted.
- See the path `same-float-sum-on-any-threads` if several threads add and the result must have the same bits each time.
- With D and E the result does not depend on the width of the vectors: the same bits on every processor.
- A compiler does not make vectors out of A unless it may change the order of the additions.
- A build that lets the compiler reorder floats removes the carried digits of L and M.
- L and M give NaN, not infinity, once a value or the sum is infinite.
- Not exactly the same result: within rounding: the order of the additions differs.
