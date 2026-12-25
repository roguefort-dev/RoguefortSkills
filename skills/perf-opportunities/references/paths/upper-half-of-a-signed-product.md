# Upper half of a signed product

Problem: Take the upper 32 bits of the product of two signed 32-bit numbers.

Search words: mulhi, multiply-high, widen, emulation

## Versions

- **A**: the product of the absolute values is put together from four products of 16-bit halves; the sign is mended at the end
- **B** `xxhash-019`: the upper halves are taken with a shift that keeps the sign; four products are added in an order in which no sum runs over, and no sign is mended
- **C** `fmt-039`: one product of 64 bits, shifted down by 32. Not if neither the language nor the processor has a product of twice the width.

## Go straight to

- size: any: **C** (`fmt-039`). Gain over A 1.72-8.5x, B 1.03-4.5x.
  - If neither the language nor the processor has a product of twice the width: **B** (`xxhash-019`). Gain over A 0.96-1.91x.

## Notes

- See the path `product-of-two-64-bit-numbers` if the factors have 64 bits.
- Tested at the borders of the range, also for the smallest number times itself.
- B needs a shift to the right that keeps the sign, which C leaves open before C++20 but all common compilers give.
