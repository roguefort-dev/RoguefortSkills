# Half floats to and from wide ones

Problem: Convert floats of 16 bits into floats of 32 bits.

Search words: half precision, f16c, half float

## Versions

- **A**: sign, exponent and digits are taken apart; a loop shifts the digits of subnormal numbers
- **B**: the same, but the leading zeros of a subnormal number are counted with one instruction
- **C** `ffmpeg-070`: a table with the result for each of the 65,536 inputs. Takes more memory.
- **D** `ispc-018`: the bits are shifted into place; for a subnormal number a float subtraction does the rest
- **E** `ispc-018`: the same in 8 lanes, with a mask in place of the branch. Needs AVX2.
- **F** `ffmpeg-296`: 8 numbers by the instruction of the processor. Not on a processor without F16C.

## Go straight to

- hits: only normal numbers: **F** (`ffmpeg-296`). Gain over A 23x, B 23-24x, C 11-12x, D 17-18x, E 3.3-3.6x.
  - On a processor without F16C: **E** (`ispc-018`). Gain over A 6.5-7.1x, B 6.8-7.1x, C 3.3-3.4x, D 5.0-5.3x.
    - On a processor without AVX2: **C** (`ffmpeg-070`). Gain over A 2.1x, B 2.1x, D 1.54x.
      - If memory is tight: **D** (`ispc-018`). Gain over A 1.33x, B 1.33x.
- hits: one in four is subnormal: **F** (`ffmpeg-296`). Gain over A 82-85x, B 57-59x, C 10-12x, D 55x, E 3.3-3.6x.
  - On a processor without F16C: **E** (`ispc-018`). Gain over A 24-25x, B 17x, C 3.1-3.3x, D 15-17x.
    - On a processor without AVX2: **C** (`ffmpeg-070`). Gain over A 8.2x, B 5.7x, D 5.5x.
      - If memory is tight: **D** (`ispc-018`). Gain over A 1.48x, B 1.02x.
- Anything else: **D** (`ispc-018`), the best over all measured cases without special needs. Gain over A 1.31-1.54x.

## Notes

- See the path `fractions-to-half-floats` if 16-bit fractions have to become floats of 16 bits.
- See the path `floats-narrowed-to-half-floats` for the other direction.
- D and E give -0 for 0 if the thread rounds down.
- E and F take whole groups of 8 numbers; a shorter rest goes through D.
- The table has 256 KB and pushes other data out of the caches.
- Not exactly the same result: within the bits of a NaN: F turns a signalling NaN into a quiet one, the others keep it.
