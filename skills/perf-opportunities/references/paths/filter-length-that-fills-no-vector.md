# Filter length that fills no vector

Problem: Compute a filter whose number of taps is not a multiple of the vector width.

Search words: fir, convolution, inner product, remainder loop

## Versions

- **A**: full vectors, then a loop for the remaining taps one by one
- **B** `cmsisdsp-025`: full vectors, then one step with a mask; compiled for plain x86-64 it is a full load with an AND, which also reads behind the end. Needs AVX2.
- **C** `speexdsp-039`: the list of taps is filled up with zeros to a multiple of the vector width when it is made

## Go straight to

- size: 7 to 64 taps: **C** (`speexdsp-039`). Gain over A 1.47-4.8x, B 0.91-1.35x.

## Notes

- See the path `vector-loop-tail` if the length is given and nothing may be read behind the end.
- See the path `short-filter-over-an-array` if the question is how to compute a short filter at all.
- The input must have room behind its end for the extra taps, or the last outputs would read past it. A NaN or an infinity there times zero is NaN.
- Not exactly the same result: within rounding: the sums are added in another order.
