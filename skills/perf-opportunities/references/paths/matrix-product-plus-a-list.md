# Matrix product plus a list

Problem: Compute y = max(m * x + b, 0) for a matrix and two lists.

Search words: gemv, relu, neural network, matrix vector, fusion

## Versions

- **A**: the product goes into a new list, the sum into a second one, then the maximum into y
- **B**: the product goes into a new list, the rest is one loop. Not if y overlaps the list b and does not begin at the same place.
- **C** `pcsx2-274`: a test whether y overlaps m or x; if not, as D, else as B. Not if y overlaps the list b and does not begin at the same place.
- **D** `cmsisdsp-001`: each row of the product is used as soon as it is known. Not if y may share memory with an input.

## Go straight to

- size: up to about 64 x 64: **D** (`cmsisdsp-001`). Gain over A 1.10-4.3x, B 1.02-3.0x, C 1.00-1.09x.
  - If y may share memory with an input: **C** (`pcsx2-274`). Gain over A 1.10-3.9x, B 1.02-2.8x.
    - If y overlaps the list b and does not begin at the same place: **A**.
- size: about 512 x 512: **A**. Gain over B 0.99x, C 1.00-1.01x, D 0.99-1.01x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `formula-over-arrays` if each place depends only on the same place of the inputs.
