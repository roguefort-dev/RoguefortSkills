# Gains between two speakers

Problem: Compute the cosine and the sine of one angle between 0 and a quarter turn, as gains for two speakers.

Search words: pan, equal power, sincos, quarter wave

## Versions

- **A**: two calls of the library
- **B** `opus-023`: a table of a quarter sine; the cosine is read from the mirrored place. Not exact.
- **C** `opus-023`: the same, with the nearest entry. Not exact.
- **D** `libvips-033` + `opus-023`: the same table, two entries are mixed
- **E** `volk-004`: two polynomials of one angle, turned by an eighth of a circle
- **F** `filament-094`: one short polynomial that is exact at the ends and in the middle, used for both. Not exact.

## Go straight to

- use: hundreds of positions at once: **F** (`filament-094`). Gain over A 15-44x, B 3.2-7.3x, C 3.2-7.4x, D 5.0-10x, E 1.64-1.78x.
  - If the result must be exact: **E** (`volk-004`). Gain over A 8.3-27x, D 2.8-6.1x.
- use: one position now and then between other work: **A**. Gain over B 0.95x, C 0.95-0.98x, D 0.97x, E 0.94x, F 0.94-0.95x.
- Anything else: **E** (`volk-004`), the best over all measured cases without special needs. Gain over A 1.06-27x.

## Notes

- Limit the position to the ends before it is turned into a place of the table: outside of the range of whole numbers the conversion is not defined in some languages.
- Not exactly the same result: within the error of 32-bit floats for D and E, below a thousandth for B, C and F.
