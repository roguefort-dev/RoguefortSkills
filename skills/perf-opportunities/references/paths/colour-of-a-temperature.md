# Colour of a temperature

Problem: Work out three smooth curves (the colour of a glowing body) for one temperature or a list of them.

Search words: blackbody, curve fit

## Versions

- **A** `libvips-033`: a table with 321 entries of three numbers, two neighbours are mixed
- **B** `libvips-033` + `supercollider-035`: the same table with start and slope of each piece
- **C** `ispc-056`: 8 sections with a short formula (a / x + b * x + c); the section is found by a loop. Not if the error must not be larger than that of the table.
- **D** `ispc-056`: the same, the section is the number of limits passed. Not if the error must not be larger than that of the table.
- **E** `ispc-056`: one polynomial of degree 8 for each channel
- **F**: the exact formula with three exponentials
- **G** `ispc-056`: the 8 sections for eight temperatures at once, coefficients in registers. Not if the error must not be larger than that of the table. Needs AVX2.

## Go straight to

- use: a list of temperatures: **G** (`ispc-056`). Gain over A 3.7-4.0x, B 3.3-3.6x, C 17-25x, D 5.5-7.1x, E 1.59-3.8x, F 12-16x.
  - If the error must not be larger than that of the table: **E** (`ispc-056`). Gain over A 0.97-2.5x, B 0.96-2.0x, F 3.2-9.9x.
- use: single ones, with table and coefficients out of the cache:
  - Compiled for plain x86-64: **A** (`libvips-033`). Gain over B 1.13x, C 3.2x, D 1.57x, E 1.62x, F 1.70x.
  - Compiled with AVX-512 allowed: **B** (`libvips-033` + `supercollider-035`). Gain over A 1.19x, C 3.3x, D 1.71x, E 1.85x, F 1.87x.
- Anything else: **A** (`libvips-033`), the best over all measured cases without special needs.

## Notes

- See the path `inverse-of-a-falloff` if a falling curve must be inverted: the distance is wanted for a random number.
- Table and curves hold for 800 to 12,000 K; limit the temperature to that range first.
- The coefficients were fitted by least squares; for other curves the error must be found again.
- Dividing in G costs nearly the same for one lane or eight; G also needs FMA.
- G takes eight at a time; the last ones of a list need a way of their own.
- Not exactly the same result: within the error: F is the most exact; E is closer than the table; C, D and G are the coarsest.
