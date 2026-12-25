# Length of gradient vectors

Problem: Give the length of many small vectors with x and y in 8 bits as a rounded number.

Search words: square root, magnitude, norm, squared

## Versions

- **A**: the square root of the sum of squares, x and y in arrays of their own
- **B**: the same with x and y side by side in one array. Needs a storage order of its own.
- **C** `volk-027`: x and y side by side; one instruction squares and adds each pair, then a vector square root. Needs a storage order of its own.
- **D** `libvips-051`: the sum of the absolute values. Not exact.
- **E** `libvips-051`: the sum of the absolute values, x and y side by side. Not exact. Needs a storage order of its own.

## Go straight to

- size: any: **D** (`libvips-051`). Gain over A 16-68x, B 17-72x, C 6.0-25x, E 1.00-22x.
  - If the result must be exact: **C** (`volk-027`). Gain over A 2.7-3.9x, B 2.9-3.8x.
    - If the storage order is given: **A**.

## Notes

- See the path `gradients-longer-than-a-limit` if the length is only compared with a limit.
- The sum of absolute values lies between the length and 1.42 times the length, and stops at 255.
