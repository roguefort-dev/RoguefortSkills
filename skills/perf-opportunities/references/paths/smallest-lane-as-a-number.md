# Smallest lane as a number

Problem: Find the smallest number of each vector of 8 floats or of eight whole numbers of 16 bits, as a single number.

Search words: horizontal, phminposuw, reduction

## Versions

- **A**: floats: the vector is stored and the 8 numbers are compared one by one. Needs AVX2.
- **B** `highway-082`: floats: minimum of the two halves, of the two quarters, then of the last two lanes. Needs AVX2.
- **C**: floats: three times the minimum with the vector whose parts have changed places; the lowest lane is taken. Needs AVX2.
- **D**: numbers of 16 bits: they are compared one by one
- **E**: numbers of 16 bits: minimum of the two halves, then of the quarters, then of the last two. Not if a processor without SSE4.1 must run it.
- **F** `highway-082`: unsigned numbers of 16 bits: one instruction, phminposuw. Not if a processor without SSE4.1 must run it.

## Go straight to

- shape: 8 floats: **B** (`highway-082`). Gain over A 1.33-1.51x, C 1.00x.
- shape: eight unsigned numbers of 16 bits: **F** (`highway-082`). Gain over D 2.2-5.2x, E 1.18-1.28x.
  - If a processor without SSE4.1 must run it: **D**.

## Notes

- See the path `smallest-lane-for-all-lanes` if all lanes need the result.
- The floats were measured without NaN and without zeros of both signs; the versions can differ then.
- The instruction in F is for unsigned numbers. Turn the top bit of signed ones before and after; for the largest number turn all bits.
