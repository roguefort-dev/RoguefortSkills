# Sum of multiples of points

Problem: Add up multiples of several points on a curve, with factors that everybody may know.

Search words: multi-scalar multiplication, straus, shamir

## Versions

- **A**: each multiple on its own, bit by bit, then the sum. Its time depends on the input: not for secrets.
- **B** `boringssl-007`: one row of doublings for all points, bit by bit. Its time depends on the input: not for secrets.
- **C** `boringssl-008`: each multiple on its own; the factor is written with few odd digits, plus and minus, and 4 odd multiples stand in a table. Its time depends on the input: not for secrets.
- **D** `boringssl-008`: the same with 8 odd multiples. Its time depends on the input: not for secrets.
- **E** `boringssl-007` + `boringssl-008`: one row of doublings for all, sparse digits, 4 odd multiples of each point. Its time depends on the input: not for secrets.
- **F** `boringssl-007` + `boringssl-008`: the same with 8 odd multiples. Its time depends on the input: not for secrets.
- **G** `boringssl-007` + `boringssl-008`: the same, and the tables were made before. Not if the points are new each time. Its time depends on the input: not for secrets.

## Go straight to

- size: factors of about 252 bits: **F** (`boringssl-007` + `boringssl-008`). Gain over A 1.25-5.3x, B 1.25-2.1x, C 1.02-4.3x, D 1.00-4.2x, E 1.02-1.08x, G 0.85-0.96x. Slower than G in "32 products, factors of 252 bits" (compiled with AVX-512).
- size: factors of about 64 bits: **G** (`boringssl-007` + `boringssl-008`). Gain over A 2.2-4.4x, B 1.51-1.96x, C 1.87-3.8x, D 1.93-3.9x, E 1.18-1.40x, F 1.26-1.49x.
  - If the points are new each time: **E** (`boringssl-007` + `boringssl-008`). Gain over A 1.84-3.1x, B 1.28-1.41x, C 1.58-2.7x, D 1.62-2.8x, F 1.06-1.07x.
- size: 252 bits, of which only 1 in 16 is set: **B** (`boringssl-007`). Gain over A 1.81-5.2x, C 1.86-5.3x, D 1.87-5.3x, E 1.04-1.15x, F 1.06-1.22x, G 0.98-0.99x.

## Notes

- See the path `many-equations-of-signatures` if many equations have to be tested.
- See the path `many-multiples-of-one-point` if the point is always the same or the factor is secret.
- None of these is for a secret factor: time and memory reads follow its bits.
- Factors of 64 bits and those with 1 bit in 16 set were timed with 2 and 8 points only.
