# Constants along a chain of steps

Problem: Compute a chain of scales and offsets for each float, then multiply the result with two lights and add both products.

Search words: fma, multiply-add, constant folding, shader

## Versions

- **A**: every step as it is written: x / 255 * 2 - 1, then * k + b, then y * d + y * a
- **B** `liquiddsp-036`: the division by a constant is a product with its reciprocal
- **C** `liquiddsp-036`: the same for a divisor known only at run time; the reciprocal is made once
- **D** `filament-024`: all constants of the chain merged into one scale and one offset
- **E** `skia-072`: y * (d + a) in place of y * d + y * a
- **F** `liquiddsp-036` + `filament-024` + `skia-072`: all three
- **G**: the original steps with two fused operations, eight floats at a time. Needs AVX2.

## Go straight to

- size: arrays that fit the caches: **G**. Gain over A 1.02-1.97x, B 0.98-1.60x, C 1.00-1.59x, D 1.00-1.63x, E 1.02-1.76x, F 1.01-1.41x.
  - On a processor without AVX2: **F** (`liquiddsp-036` + `filament-024` + `skia-072`). Gain over A 1.40x, B 1.13x, C 1.13x, D 1.15x, E 1.25x.
- size: arrays far larger than the caches:
  - Compiled for plain x86-64: **D** (`filament-024`). Gain over A 1.03x, B 1.03x, C 1.03x, E 1.02x, F 1.00x, G 0.93x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.05x, C 1.05x, D 1.06x, E 1.02x, F 1.01x, G 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `matrix-times-two-vectors-added` if the shared factor is a matrix.
- See the path `formula-with-products-of-three-numbers` if the factors are variables that stand in several products.
- The compiler does none of this for real numbers by itself, since the last bits change; for whole numbers it merges the constants without help.
- If one of the two products is needed elsewhere as well, y * (d + a) saves nothing.
- The merged forms can overflow, or avoid an overflow, at other values than the steps one by one.
- G also needs the fused operations (FMA).
- Not exactly the same result: within a few units in the last place if all terms have the same sign; far more where a product and an offset, or the two lights, nearly cancel.
