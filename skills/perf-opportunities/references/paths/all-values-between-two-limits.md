# All values between two limits

Problem: Are all numbers of an array between two limits, and none of them NaN?

Search words: range check

## Versions

- **A**: three arrays of answers (below, above, NaN), each searched for a yes
- **B**: the same arrays, but the next one is made only if the one before had no yes
- **C** `curl-014`: one loop with both compares and an exit at the first wrong number
- **D**: one loop that joins all answers with OR and tests them once at the end
- **E** `curl-014` + `memchr-021`: one loop that joins the answers of 64 numbers before each exit
- **F**: one pass that finds the smallest and the largest number and whether there was a NaN
- **G**: vectors of 4 numbers, an exit after each. Needs AVX2.
- **H** `memchr-021`: the answers of 2 vectors joined before each exit. Needs AVX2.
- **I** `memchr-021`: the answers of 4 vectors joined before each exit. Needs AVX2.

## Go straight to

- size: about 4 numbers: **G**. Gain over A 23-26x, B 27-28x, C 1.22-1.24x, D 1.28-1.37x, E 1.35-1.44x, F 1.81-2.1x, H 1.33-1.40x, I 1.39-1.47x.
  - On a processor without AVX2: **C** (`curl-014`). Gain over A 19x, B 22x, D 1.05x, E 1.18x, F 1.72x.
- size: about 100 numbers or more: **I** (`memchr-021`). Gain over A 3.6-1301x, B 2.5-887x, C 1.50-11x, D 1.06-377x, E 1.06-3.0x, F 1.02-632x, G 1.00-1.68x, H 1.00-1.09x.
  - On a processor without AVX2: **E** (`curl-014` + `memchr-021`). Gain over A 4.8-473x, B 3.1-322x, C 0.55-3.3x, D 0.82-137x, F 1.23-230x. Slower than C in "10000 numbers, number 10 is wrong" (compiled for plain x86-64), D in "100 numbers, all valid" (compiled for plain x86-64).
- Anything else: **E** (`curl-014` + `memchr-021`), the best over all measured cases without special needs. Gain over A 2.7-473x.

## Notes

- Write the test as "not (x >= low and x <= high)": it is true for NaN too. "x < low or x > high" lets NaN through.
- A limit that is NaN itself gives "yes" in A and B and "no" in the loops.
- F as measured says "no" by mistake if infinity is allowed as a limit and all numbers of a lane are infinite.
