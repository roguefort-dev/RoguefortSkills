# Sums of lists with different widths

Problem: Add a list of bytes and a list of 16-bit numbers place by place into a list of 32 bits, and sum up both lists.

Search words: loop fusion, aliasing, widen, reduction, auto-vectorization

## Versions

- **A**: one loop does all of it, with a sum of 64 bits
- **B** `ppsspp-218`: a loop for each width, with sums of 32 bits that are emptied after each 65,536 items

## Go straight to

- size: about 16 items:
  - Compiled for plain x86-64: **B** (`ppsspp-218`). Gain over A 1.22x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.43x.
- size: a thousand items or more: **B** (`ppsspp-218`). Gain over A 1.14-2.4x.
- Anything else: **B** (`ppsspp-218`), the best over all measured cases without special needs. Gain over A 0.70-2.4x. Slower than A in "16 items of 1 and 2 bytes, ns per item" (compiled with AVX-512).

## Notes

- See the path `pointers-that-may-overlap` if overlap of the lists is the problem.
- The output must not overlap the two lists: B reads them again after it has been written.
