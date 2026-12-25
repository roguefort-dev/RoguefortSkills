# Gradients longer than a limit

Problem: Count the small vectors that are longer than a limit.

Search words: square root, squared, norm, magnitude

## Versions

- **A**: the square root of the sum of squares is compared with the limit
- **B** `liquiddsp-047`: the sum of squares is compared with the square of the limit
- **C** `libvips-051`: the sum of the absolute values is compared with the limit. Not exact.

## Go straight to

- size: any: **C** (`libvips-051`). Gain over A 1.59-3.5x, B 1.16-1.58x.
  - If the result must be exact: **B** (`liquiddsp-047`). Gain over A 1.37-2.3x.

## Notes

- The limit must not be negative, and the squares must fit in the number type. C counts too many vectors: also those whose length lies between the limit divided by 1.42 and the limit.
