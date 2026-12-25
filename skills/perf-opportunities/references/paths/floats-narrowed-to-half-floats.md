# Floats narrowed to half floats

Problem: Convert floats of 32 bits into floats of 16 bits.

Search words: half precision, f16c, half float, rounding

## Versions

- **A**: a branch for each kind (NaN, too large, normal, subnormal, too small), rounded to the nearest
- **B**: a table of bases and shifts by sign and exponent; the digits are cut off. Not exact.
- **C** `ispc-019`: a multiplication by a power of two moves the exponent, then the bits are shifted; the digits are cut off. Not exact.
- **D** `ispc-019`: the same with a step that rounds; a few results are still not the nearest. Not exact.
- **E** `ispc-019`: 8 lanes, the digits are cut off. Needs AVX2. Not exact.
- **F** `ispc-019`: 8 lanes with the step that rounds. Needs AVX2. Not exact.
- **G** `ffmpeg-296`: 8 numbers by the instruction of the processor. Not on a processor without F16C.

## Go straight to

- hits: only normal numbers: **G** (`ffmpeg-296`). Gain over A 28-30x, B 7.7-7.8x, C 20-22x, D 21-22x, E 1.84-2.1x, F 2.4-2.6x.
  - On a processor without F16C: **E** (`ispc-019`). Gain over A 14-15x, B 3.7-4.2x, C 9.3-12x, D 10-12x, F 1.24-1.28x.
    - On a processor without AVX2: **B**. Gain over A 3.6x, C 2.8x, D 2.8x.
      - If the result must be exact: **A**.
- hits: one in four becomes subnormal: **G** (`ffmpeg-296`). Gain over A 39-41x, B 7.7x, C 28x, D 30-31x, E 7.2-8.4x, F 9.2-9.7x.
  - On a processor without F16C: **B**. Gain over A 5.1-5.3x, C 3.6-3.7x, D 3.9-4.1x, E 0.94-1.09x, F 1.20-1.25x.
    - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `half-floats-to-and-from-wide-ones` for the other direction.
- See the path `fractions-to-half-floats` if the numbers are 16-bit fractions, not floats.
- C to F give 0 for results that are subnormal if the thread runs with "flush to zero".
- B turns a NaN into infinity if its upper ten digits are zero. Test for NaN first if one can come.
- E, F and G take whole groups of 8 numbers; a shorter rest needs one of the others that rounds in the same way.
- The instruction takes the way of rounding as a constant; pass "to nearest" to get the results of A.
- Not exactly the same result: within one unit in the last place, and the bits of a NaN; A and G give the nearest number.
