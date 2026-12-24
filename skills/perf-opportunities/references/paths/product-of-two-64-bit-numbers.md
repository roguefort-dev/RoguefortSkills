# Product of two 64 bit numbers

Problem: Multiply two 64-bit numbers and keep all 128 bits of the product.

## Versions

- **A**: one bit after the other, with shifts and additions
- **B** `simdjson-084`: four products of 32-bit halves, put together with shifts
- **C** `simdjson-084`: the wide multiplication of the machine (a 128-bit type or an intrinsic)

## Go straight to

- size: any: **C** (`simdjson-084`). Gain over A 44-46x, B 1.63x.

## Notes

- Keep B for machines and compilers that have no 128-bit product.
