# Colour difference

Problem: Test for pairs of pixels whether their weighted colour distance (root of a sum of squares) is below a limit.

Search words: euclidean, square root, squared distance, similarity

## Versions

- **A**: the square root of each pair in double precision, one at a time
- **B**: a loop without branches with roots in single precision, which the compiler turns into vectors
- **C** `snes9x-026`: a table of 2^24 distances, by the three differences with their lowest bit cut off. Not exact. Takes more memory.
- **D** `ppsspp-187` + `liquiddsp-046`: the sum of the squares is compared with the square of the limit

## Go straight to

- size: any: **D** (`ppsspp-187` + `liquiddsp-046`). Gain over A 3.9-13x, B 1.20-1.27x, C 3.1-19x.

## Notes

- C is right only if all differences are even, as in the measured pictures.
- This holds for a limit that is a whole number from 0 up. If the limit can be negative, answer "no" before squaring it.
- The square of the limit must fit into the type of the sum.
- B is exact for 8 bits in each channel. With more bits the sum has no exact place in single precision.
- Not exactly the same result: within the lowest bit of each difference, which C cuts off; A, B and D give the same answer.
