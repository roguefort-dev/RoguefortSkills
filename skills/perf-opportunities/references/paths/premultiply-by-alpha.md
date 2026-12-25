# Premultiply by alpha

Problem: Multiply the three colours of 8-bit pixels by their alpha and divide by 255, rounded.

Search words: premultiplied, fixed point, blending, rgba

## Versions

- **A**: through 32-bit floats and back
- **B** `libvips-050`: t = colour * alpha + 128, then (t + (t >> 8)) >> 8, all in 16 bits
- **C** `dolphin-248`: colour * alpha + 127, times a constant, shifted right by 23, in 32 bits
- **D** `ares-141`: colour and alpha become fractions of 16 bits, and the high half of their product is rounded to 8 bits. Not exact.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **C** (`dolphin-248`). Gain over A 1.62-1.66x, B 1.08-1.31x, D 1.52-1.72x.
  - Compiled with AVX-512 allowed: **B** (`libvips-050`). Gain over A 1.52-1.61x, C 1.33-1.41x, D 1.35-1.42x.

## Notes

- See the path `one-colour-through-a-mask` if one colour is blended through a mask.
- See the path `layer-over-a-picture` if the pixels are blended over others at once.
- See the path `dim-packed-pixels` if all pixels are multiplied by the same factor.
- See the path `undo-premultiplied-alpha` for the other direction, the division by alpha.
- The fractions of 16 bits can be off by one step; the other versions are equal for all pairs of colour and alpha.
- The loop leaves vectors to the compiler, which chooses other instructions in each build; that is why the two builds have different winners.
