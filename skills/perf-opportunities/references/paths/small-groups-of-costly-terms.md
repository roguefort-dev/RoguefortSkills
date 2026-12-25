# Small groups of costly terms

Problem: Many small groups, each the sum of a few sines of 32-bit floats.

Search words: fourier, sincos, additive synthesis, transpose

## Versions

- **A**: group by group, the sine of the library for each term
- **B** `faust-056`: the sines of all groups go into one table in a single loop, with the library; then each group is added up
- **C** `cmsisdsp-028`: group by group, the sine as a polynomial without call or branch. Not if arguments can be far above 1,000, infinite or NaN.
- **D** `faust-056` + `cmsisdsp-028`: a table of all terms with the polynomial, then each group is added up. Not if arguments can be far above 1,000, infinite or NaN.
- **E** `faust-056` + `cmsisdsp-028` + `rayon-027`: the same, the terms of a group are added in pairs. Not if arguments can be far above 1,000, infinite or NaN.
- **F** `ffmpeg-174` + `cmsisdsp-028`: term 1 of all groups, then term 2 of all groups, with the polynomial; the inputs lie in that order. Needs a storage order of its own. Not if arguments can be far above 1,000, infinite or NaN.

## Go straight to

- shape: all groups have the same number of terms; size: about 8 groups: **D** (`faust-056` + `cmsisdsp-028`). Gain over A 4.5-15x, B 4.8-14x, C 2.6-5.8x, E 1.32-1.86x, F 0.98-2.0x.
  - If arguments can be far above 1,000, infinite or NaN: **A**. Gain over B 0.95-1.15x.
- shape: all groups have the same number of terms; size: 64 groups or more: **F** (`ffmpeg-174` + `cmsisdsp-028`). Gain over A 9.6-42x, B 9.3-40x, C 3.7-11x, D 1.25-3.0x, E 1.62-4.0x.
  - If the storage order is given: **D** (`faust-056` + `cmsisdsp-028`). Gain over A 7.4-22x, B 6.9-21x, C 2.8-6.0x, E 1.29-2.0x.
    - If arguments can be far above 1,000, infinite or NaN: **A**. Gain over B 0.89-1.01x. Slower than B in "4096 groups of 3" (compiled for plain x86-64).
- shape: groups of different size: **D** (`faust-056` + `cmsisdsp-028`). Gain over A 6.0-14x, B 6.1-15x, C 2.5-5.2x, E 1.30-1.66x.
  - If arguments can be far above 1,000, infinite or NaN: **A**. Gain over B 1.00-1.06x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `cosine-of-every-angle` if a long list of angles is worked out without groups.
- F works only if all groups have the same number of terms.
- E needs at least one term in each group: for an empty group it takes a wrong number or reads past the end.
- Not exactly the same result: within rounding: the error of the polynomial is about that of the library for arguments up to about 1,000.
