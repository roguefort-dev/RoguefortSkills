# Pitch in octaves to a frequency

Problem: Turn a pitch in octaves into a frequency, a constant times two to the power of the pitch.

Search words: exp2, midi, oscillator, synth

## Versions

- **A**: the power function of the library
- **B** `x264-036`: a table of 8,192 steps for one octave times a table of whole octaves, 64 KB
- **C** `x264-036` + `ffmpeg-120`: the same table in 32-bit floats, 32 KB, and the whole octaves are added to the exponent bits
- **D** `libvips-033`: a table of 256 steps with a straight line between two entries
- **E** `cmsisdsp-028`: a polynomial of the sixth degree for the part behind the point, and the whole octaves go into the exponent bits
- **F** `volk-047`: the pitch is scaled and its bits are taken as the bits of a float. Not exact.

## Go straight to

- use: lists of pitches: **F** (`volk-047`). Gain over A 9.9-20x, B 3.5-6.6x, C 3.6-7.5x, D 6.1-11x, E 3.3-6.2x.
  - If the result must be exact:
    - Compiled for plain x86-64: **B** (`x264-036`). Gain over A 2.8-3.0x, C 1.01-1.05x, D 1.69-1.81x, E 1.57-1.72x.
    - Compiled with AVX-512 allowed: **E** (`cmsisdsp-028`). Gain over A 5.5-5.8x, B 1.78-2.0x, C 2.1-2.2x, D 3.2-3.3x.
- use: single values, each waits for the one before: **B** (`x264-036`). Gain over A 1.21-1.23x, C 1.03-1.05x, D 1.41-1.42x, E 2.2x, F 0.94-0.96x.
- use: a few hundred values now and then, after other data has filled the caches: **F** (`volk-047`). Gain over A 3.1-3.2x, B 3.9-4.2x, C 3.2-3.5x, D 1.58-1.63x, E 1.44-1.46x.
  - If the result must be exact: **E** (`cmsisdsp-028`). Gain over A 2.1-2.2x, B 2.7-2.9x, C 2.3-2.4x, D 1.08-1.14x.
- Anything else: **E** (`cmsisdsp-028`), the best over all measured cases without special needs. Gain over A 0.55-5.8x. Slower than A in "each waits for the one before" (compiled for plain x86-64).

## Notes

- See the path `logarithm-from-a-small-table` for the other way, from a number to its logarithm.
- All but A hold only for the range of pitches they were made for, here from 0 to below 16. Test the range first if it is not certain.
- B and C move in steps of about 0.15 cent.
- Convert to whole numbers without a test for the range; conversions with that test, such as `as` in Rust, can keep the compiler from vectors.
- The library function for a power of two, exp2, is what compilers make of A; it is as slow.
- Not exactly the same result: within a fifth of a cent; the version marked as approximate within about half a semitone.
