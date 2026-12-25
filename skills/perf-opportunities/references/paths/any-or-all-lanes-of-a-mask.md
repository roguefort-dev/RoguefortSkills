# Any or all lanes of a mask

Problem: Stop a loop over AVX vectors of 8 floats as soon as any lane, or every lane, is below a limit.

Search words: movemask, testz

## Versions

- **A**: the mask is stored and its lanes are tested one by one
- **B**: the largest or the smallest lane of the mask is found by three steps and tested. Needs AVX2.
- **C** `simdjson-073`: movmskps brings one bit of each lane into a register, which is compared
- **D**: one test instruction (vtestps) sets the flags from the mask

## Go straight to

- size: any: **D**. Gain over A 1.11-2.7x, B 1.00-2.3x, C 1.00-1.44x.

## Notes

- The mask must come from a comparison: C and D look only at the top bit of each lane.
- C is the one to take if the place of the lane is needed too.
