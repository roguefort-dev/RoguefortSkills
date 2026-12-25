# Prefix sums in single precision

Problem: Running sums of a row of 32-bit floats, stored as 32-bit floats.

Search words: scan, cumulative

## Versions

- **A**: a running sum in 64 bits, rounded when stored
- **B**: a running sum in 32 bits
- **C**: a running sum for each block of 64, and a start for each block that is summed in 64 bits
- **D** `ffmpeg-148`: sums inside 8 lanes in three steps, then the last output of the block before is added. Needs AVX2.
- **E** `meshopt-044`: the same three steps, but the start of the next block comes from its inputs and not from the last output. Needs AVX2.
- **F** `eigen-005` + `meshopt-044`: sums of pairs, of fours and so on, in place, then back down
- **G**: the mean is taken off and stored beside the sums. Not if the reader cannot add the mean times the distance to a difference of two sums.

## Go straight to

- size: any; use: speed counts: **E** (`meshopt-044`). Gain over A 3.0-5.3x, B 2.1-4.6x, C 2.9-4.0x, D 0.84-1.59x, F 3.8-7.6x, G 5.3-9.1x. Slower than D in "64 values, 0 to 1: ns per value" (compiled for plain x86-64).
  - On a processor without AVX2: **C**. Gain over A 1.03-1.32x, B 0.73-1.14x, F 1.26-1.89x, G 1.85-2.3x. Slower than B in "64 values, around zero: ns per value" (compiled for plain x86-64).
- use: the error of a sum over a few neighbours counts; shape: values that all have the same sign (fewest millionths): **G**. Gain over A 9.6-676x, B 18-1409x, C 18-713x, D 12-806x, E 12-806x, F 13-1049x.
  - If the reader cannot add the mean times the distance to a difference of two sums: **A**. Gain over B 1.91-2.1x, C 1.05-1.91x, D 1.18-1.20x, E 1.18-1.20x, F 1.36-1.55x.

## Notes

- Not exactly the same result: within rounding: G has by far the smallest error if the values lie around a mean other than zero, A is next, B is the worst for long rows.
