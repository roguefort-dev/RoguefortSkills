# Slope of an error function

Problem: Improve a factor x step by step until a * x fits b best over a long list; each step needs the summed error at three places near x.

Search words: newton, parabola, squared error, one pass, quantized

## Versions

- **A**: a loop over all items for each of the three places, one item at a time
- **B**: the same three loops with 8 lanes and four sums side by side. Needs AVX2.
- **C** `x264-065`: one loop computes the errors of all three places for each group of 8 items. Needs AVX2.
- **D** `opus-045` + `x264-065`: the same, but the outer places are made from the middle one: a * e is subtracted and added. Needs AVX2.
- **E** `astcenc-039`: only if the error of an item is its plain square: one loop with 8 lanes sums a * a, a * b and b * b; from these three numbers the error at any place follows without the items. Needs AVX2.
- **F** `astcenc-039`: the same three sums, one item at a time

## Go straight to

- shape: the error of an item is its plain square: **E** (`astcenc-039`). Gain over A 7.2-147x, B 2.8-22x, C 1.97-6.7x, D 1.95-7.7x, F 1.36-8.4x.
  - On a processor without AVX2: **F** (`astcenc-039`). Gain over A 5.3-18x.
- shape: the error of an item is a square that is limited: **C** (`x264-065`). Gain over A 3.4-21x, B 1.33-3.5x, D 1.00-1.40x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The versions with lanes also use fused multiply-add. Keep several sums side by side, or each addition waits for the one before.
- The sums were kept in 32-bit floats for 4,096 items at a time and then added to a 64-bit float.
- If only the best factor is wanted and the error is a plain square, no steps are needed: it is the sum of a * b divided by the sum of a * a.
- Not exactly the same result: within rounding of the sums: the final factor agreed to about five digits.
