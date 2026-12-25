# Pictures mixed as light

Problem: Draw 8-bit pixels over a picture so that the colours mix as light: from bytes to light by a table, mixed, and back by a second table.

Search words: gamma, blending, srgb

## Versions

- **A**: every pixel goes through both tables
- **B** `harfbuzz-098`: a branch copies opaque pixels and leaves out clear ones
- **C** `skia-058`: the same branch; almost clear counts as clear, almost opaque as opaque. Not exact.

## Go straight to

- shape: a drawing with long runs of opaque and clear pixels:
  - Compiled for plain x86-64: **B** (`harfbuzz-098`). Gain over A 5.6x, C 0.93x.
  - Compiled with AVX-512 allowed: **C** (`skia-058`). Gain over A 7.1x, B 1.12x.
    - If the result must be exact: **B** (`harfbuzz-098`). Gain over A 6.4x.
- shape: soft pixels everywhere: **A**. Gain over B 1.11-1.17x, C 0.99-1.04x.
- shape: runs that are almost opaque or almost clear: **C** (`skia-058`). Gain over A 7.6-9.0x, B 8.6-10x.
  - If the result must be exact: **A**. Gain over B 1.12-1.14x.
- Anything else: **B** (`harfbuzz-098`), the best over all measured cases without special needs. Gain over A 0.85-6.4x. Slower than A in "mixed as light, soft everywhere, 1000 pixels, ns per pixel" (compiled with AVX-512).

## Notes

- See the path `layer-over-a-picture` if the bytes are mixed as they are, without tables.
- The upper pixels are not multiplied by their alpha here, and the picture below is opaque.
- C can change a dark colour by many steps of a byte, because the table back to bytes is steep there.
- Not exactly the same result: within one step of a byte in almost black colours.
