# Products of two clamped halves

Problem: Clamp two halves of 16-bit numbers to 0 to 255, multiply them in pairs, shift by 9 and store bytes, which a dot product with signed weights reads next.

Search words: saturating, min/max, nnue

## Versions

- **A**: a plain loop with two clamps, a product and a shift
- **B**: both halves are clamped on both sides; a product, a shift by 9, a pack to bytes, and a shuffle that puts the pack in order. Needs AVX2.
- **C**: the same clamps; the first half is shifted by 7 to the left and the upper half of the product is taken. Needs AVX2.
- **D** `ffmpeg-086` + `pcsx2-255`: as C, but the second half is not clamped at 0: the pack turns negative products into 0. Needs AVX2.
- **E** `ffmpeg-071`: as B without the shuffle; the weights are stored in the order that the pack leaves. Not if other code reads the bytes, or if the weights cannot be stored in another order. Needs AVX2.
- **F** `ffmpeg-086` + `pcsx2-255` + `ffmpeg-071`: one clamp less and no shuffle. Not if other code reads the bytes, or if the weights cannot be stored in another order. Needs AVX2.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **C**. Gain over A 3.7-5.1x, B 0.99-1.02x, D 0.91-1.01x, E 0.91-1.00x, F 0.85-1.02x. Slower than F in "512 pairs, 60% below zero" (compiled for plain x86-64).
    - On a processor without AVX2: **A**.
  - Compiled with AVX-512 allowed: **D** (`ffmpeg-086` + `pcsx2-255`). Gain over A 0.97-1.59x, B 1.01-1.40x, C 0.93-1.20x, E 0.97-1.02x, F 0.91-1.02x.

## Notes

- One of the two halves must keep its clamp at 0. Without both, two negative numbers give a positive product.
- The vector versions take 32 numbers at once and need lengths that are multiples of 32.
- The gains between B, C, D, E and F hold for lists in the nearest cache. With 65,536 pairs, which come from farther away, the five take nearly the same time.
- Not exactly the same result: within the order of the bytes: E and F leave them in another one, and the weights must be stored in that order.
