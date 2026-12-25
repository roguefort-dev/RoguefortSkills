# Smallest lane for all lanes

Problem: Subtract from each vector of 8 floats its own smallest number.

Search words: horizontal, broadcast, permute

## Versions

- **A**: the 8 numbers are compared one by one, then the smallest is subtracted from each
- **B**: the vector is stored, the 8 numbers are compared one by one, and the result is spread to all lanes. Needs AVX2.
- **C** `highway-082`: minimum of the two halves, of the two quarters, of the last two lanes, then a broadcast. Needs AVX2.
- **D**: three times the minimum with the vector whose parts have changed places, so that every lane holds the result. Needs AVX2.

## Go straight to

- size: any: **C** (`highway-082`). Gain over A 2.1-2.5x, B 1.60-1.67x, D 1.07-1.08x.
  - On a processor without AVX2: **A**.

## Notes

- See the path `smallest-lane-as-a-number` if the result is needed as a single number, also for whole numbers of 16 bits.
- Measured without NaN and without zeros of both signs. The minimum instruction returns its second operand if one is NaN or both are zeros, so the versions can differ then.
