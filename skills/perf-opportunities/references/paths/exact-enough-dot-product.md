# Exact enough dot product

Problem: The dot product of two lists of 32-bit floats with a smaller error than sums in 32 bits have.

Search words: compensated, kahan, fused multiply-add, pairwise, widen

## Versions

- **A**: each item is converted, and all sums are done in 64 bits one by one
- **B**: the same with four vectors of 64-bit sums
- **C** `openblas-039`: runs of 32 items are summed in 32 bits with vectors; the runs are added in 64 bits. Not if the error must stay that of sums in 64 bits.
- **D** `openblas-039`: the same with runs of 128 items. Not if the error must stay that of sums in 64 bits.
- **E** `openblas-039`: the same with runs of 1,024 items. Not if the error must stay that of sums in 64 bits.
- **F** `eigen-005`: the list is halved until a part is short; parts and halves are summed in 32 bits. Not if the error must stay that of sums in 64 bits.

## Go straight to

- size: up to 2,048 items: **F** (`eigen-005`). Gain over A 2.9-16x, B 1.03-2.7x, C 1.03-1.53x, D 0.94-1.13x, E 0.97-1.20x.
  - If the error must stay that of sums in 64 bits: **B**. Gain over A 1.97-11x.
- size: 65,536 items or more: **E** (`openblas-039`). Gain over A 5.5-12x, B 0.98-2.6x, C 0.96-1.44x, D 0.99-1.09x, F 0.96-1.05x.
  - If the error must stay that of sums in 64 bits: **B**. Gain over A 3.8-12x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.97-12x.

## Notes

- See the path `dot-product-with-twice-the-digits` if the items are 64-bit floats.
- In C to F a product or a sum of a run that is too large for a 32-bit float becomes infinite, and a product that is too small becomes zero.
- Not exactly the same result: within the rounding of the sums, measured against the sum of the sizes of all products: A and B are nearly exact, C to F keep about as many digits as one 32-bit float has.
