# Size times count below a limit

Problem: Decide whether size * count stays within a limit, without being fooled by an overflow.

Search words: overflow check, multiplication, leading zeros, builtin

## Versions

- **A**: the limit is divided by the size, and the count is compared with the result
- **B** `re2-050`: the largest count that is allowed is worked out once and kept in the object; the count is compared with it. Not if the size or the limit is a new one at each question.
- **C** `duckstation-225`: the product with the overflow flag of the multiplication
- **D** `ispc-025`: if both upper halves of 32 bits are not zero the product is too large, else the cross product decides
- **E**: the product in 128 bits is compared with the limit. Not if there is no product of 128 bits.

## Go straight to

- size: any: **B** (`re2-050`). Gain over A 1.32-2.7x, C 1.10-2.5x, D 1.37-3.0x, E 1.19-1.91x.
  - If the size or the limit is a new one at each question: **C** (`duckstation-225`). Gain over A 1.07-1.35x, D 1.12-1.85x, E 0.75-1.15x. Slower than E in "1 objects, nearly all are fine" (compiled for plain x86-64).

## Notes

- See the path `products-that-may-not-fit` if whole lists are multiplied and too large products get the largest number.
- See the path `sum-that-may-overflow` if numbers are added.
- B needs 8 bytes more in each object. Make the number anew when the size or the limit changes, and give the size zero a rule of its own.
