# Sum that may overflow

Problem: Add up signed whole numbers and report an overflow.

Search words: overflow check, builtin, saturating, widen, wrap

## Versions

- **A**: a comparison and a branch after each addition
- **B** `duckstation-225`: the checked addition of the language (overflow flag of the processor), a branch after each
- **C**: sign bits of all overflows collected with OR, one test at the end
- **D**: 64-bit numbers added in 128 bits, one test at the end. Not if an overflow of a partial sum must be reported as well.
- **E** `yyjson-019`: 32-bit numbers added in 64 bits, one test at the end. Not if an overflow of a partial sum must be reported as well.
- **F** `yyjson-019` + `highway-082`: the same with vectors written by hand, folded by halves at the end. Not if an overflow of a partial sum must be reported as well.
- **G** `zstd-079`: lanes of the same width, overflow bits collected and tested after 16 numbers; if one is set, all added again in wider numbers. Not if an overflow of a partial sum must be reported as well.
- **H** `zstd-079`: the same, tested after 64 numbers. Not if an overflow of a partial sum must be reported as well.
- **I** `arrow-081`: low and high halves of 64-bit numbers added in two 64-bit sums, joined and tested at the end. Not if an overflow of a partial sum must be reported as well.

## Go straight to

- shape: 32-bit numbers:
  - Compiled for plain x86-64: **F** (`yyjson-019` + `highway-082`). Gain over A 1.91-4.8x, B 0.95-2.4x, C 2.9-5.4x, E 1.10-1.20x, G 1.01-1.50x, H 1.11-1.80x.
    - If an overflow of a partial sum must be reported as well: **B** (`duckstation-225`). Gain over A 1.41-2.1x, C 1.85-5.6x.
  - Compiled with AVX-512 allowed: **E** (`yyjson-019`). Gain over A 1.84-12x, B 1.24-5.9x, C 2.9-11x, F 1.12-2.3x, G 1.02-2.8x, H 1.00-2.7x.
    - If an overflow of a partial sum must be reported as well: **B** (`duckstation-225`). Gain over A 1.49-2.2x, C 1.94-4.9x.
- shape: 64-bit numbers; size: about 8 numbers: **B** (`duckstation-225`). Gain over A 1.82-2.1x, C 1.85-2.3x, D 1.34-3.1x, G 1.63-3.3x, I 1.39-1.65x.
- shape: 64-bit numbers; size: 100 numbers or more; rate: overflows are rare: **I** (`arrow-081`). Gain over A 2.4-6.1x, B 1.01-3.0x, C 2.2-6.4x, D 1.32-6.4x, G 0.93-5.8x.
  - If an overflow of a partial sum must be reported as well: **B** (`duckstation-225`). Gain over A 1.97-2.3x, C 2.0-2.2x.
- shape: 64-bit numbers; size: 100 numbers or more; rate: many lists overflow near their start:
  - Compiled for plain x86-64: **B** (`duckstation-225`). Gain over A 2.0-2.1x, C 2.9-5.6x, D 1.75-3.0x, G 1.23-1.88x, I 1.32-1.89x.
  - Compiled with AVX-512 allowed: **I** (`arrow-081`). Gain over A 1.91-3.2x, B 0.97-1.58x, C 3.8-6.4x, D 4.0-6.4x, G 1.60-2.1x.
    - If an overflow of a partial sum must be reported as well: **B** (`duckstation-225`). Gain over A 1.97-2.3x, C 3.1-5.3x.
- Anything else: **B** (`duckstation-225`), the best over all measured cases without special needs. Gain over A 1.41-2.3x.

## Notes

- E and F hold for up to 2 to the power 31 numbers, I for blocks of up to 2 to the power 32; then carry the sum over to a wider one.
- Versions that test at the end read the whole list also if the overflow comes early.
- Not exactly the same result: within the meaning of overflow: A to C report one as soon as a partial sum does not fit, the others only if the final sum does not fit.
