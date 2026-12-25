# Filter whose setting glides

Problem: A low-pass filter with one kept value; its cutoff glides from sample to sample in a straight line.

Search words: one-pole, coefficient, sincos, smoothing, exp

## Versions

- **A**: the factor is worked out with the exponential of the library for each sample
- **B** `supercollider-049`: the same, and at the end of a block the kept value is set to zero if it is tiny, huge or not a number
- **C** `speexdsp-006` + `supercollider-049`: the factor is worked out at the end of the block and goes there in a straight line. Not if the cutoff can go a long way inside one block. Not exact.
- **D** `kfr-027` + `supercollider-049`: two exponentials for each block; the factor is multiplied by the same number at each sample. Not exact.
- **E** `libvips-033` + `supercollider-049`: the factor is read from a table with 513 entries, mixed from two neighbours. Not exact.
- **F** `cmsisdsp-028` + `supercollider-049`: the factors of the block are worked out first, in lanes, with a short polynomial
- **G** `supercollider-049`: one factor for the whole block, worked out only if the cutoff has changed. Not if steps in the setting can be heard. Not exact.

## Go straight to

- size: any: **D** (`kfr-027` + `supercollider-049`). Gain over A 1.06-2.1x, B 1.06-1.39x, C 0.98-1.01x, E 1.01-1.27x, F 1.00-1.40x, G 0.97-1.01x.
  - If the result must be exact:
    - Compiled for plain x86-64: **B** (`supercollider-049`). Gain over A 0.96-1.77x, F 1.01-1.07x.
    - Compiled with AVX-512 allowed: **F** (`cmsisdsp-028` + `supercollider-049`). Gain over A 1.05-1.95x, B 1.06-1.12x.

## Notes

- D is right only for a cutoff that moves in a straight line inside the block. Its rounding errors add up inside a block and count most at a low cutoff.
- The table of E ends at half the sample rate, and the polynomial of F is good only up to there.
- Not exactly the same result: within a thousandth of full scale for C, D and E while the cutoff glides, near rounding for F; G holds the cutoff for a whole block; B to G also set a tiny, huge or invalid kept value to zero.
