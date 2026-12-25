# Wave read at a moving phase

Problem: Read one stored cycle of a wave at a place that moves by a constant step for each sample, and blend the two neighbours.

Search words: wavetable, phase accumulator, linear interpolation

## Versions

- **A**: the place is a 32-bit real number; after each step a test whether it has passed the end of the table; place and fraction are split by a conversion
- **B**: the same with a 64-bit real number
- **C** `pffft-005` + `liquiddsp-040`: the place is a 32-bit whole number whose full range is one cycle, so it wraps by itself; the upper bits are the index, the lower ones the fraction
- **D** `supercollider-035` + `pffft-005` + `liquiddsp-040`: the same place; the table holds for each segment a start and a slope, fitted to a fraction between 1 and 2 that is made from the bits. Takes more memory.
- **E** `supercollider-035` + `pffft-005` + `liquiddsp-040`: the same, eight samples at once with eight places. Takes more memory.
- **F** `liquiddsp-016` + `pffft-005`: a table that is 32 times as dense; the nearest entry is taken without a blend. Takes more memory. Not exact.

## Go straight to

- shape: one wave for all voices: **F** (`liquiddsp-016` + `pffft-005`). Gain over A 4.7-6.1x, B 5.7-6.5x, C 1.29-1.63x, D 1.28-1.33x, E 1.24-1.33x.
  - If memory is tight: **C** (`pffft-005` + `liquiddsp-040`). Gain over A 3.6-3.8x, B 4.0-4.4x.
- shape: 1,000 voices read 64 waves:
  - Compiled for plain x86-64: **E** (`supercollider-035` + `pffft-005` + `liquiddsp-040`). Gain over A 4.0x, B 4.2x, C 1.12x, D 1.03x, F 1.25x.
    - If memory is tight: **C** (`pffft-005` + `liquiddsp-040`). Gain over A 3.5x, B 3.8x.
  - Compiled with AVX-512 allowed: **C** (`pffft-005` + `liquiddsp-040`). Gain over A 3.5x, B 4.1x, D 1.14x, E 1.12x, F 1.27x.
- Anything else: **C** (`pffft-005` + `liquiddsp-040`), the best over all measured cases without special needs. Gain over A 3.5-3.8x.

## Notes

- See the path `signal-moved-to-another-frequency` if the wave is a cosine and sine that a signal is multiplied by.
- Largest error against a sine, of the full scale: A 0.001 to 0.003, B 1e-6, C to E 2e-5 to 3e-5, F 6e-5 to 8e-5.
- After 10 minutes the place of A was off by 0.14 of a cycle, that of C by 0.003, that of B by nothing that counts. The step of C is rounded to 32 bits.
- Bytes for a cycle of 2,048 entries: A to C 8 KB, D and E 16 KB, F 262 KB. With 64 waves F was slower than D.
- Without the fitted fraction, with the fraction made from the bits but plain samples in the table, the time was that of C.
- Not exactly the same result: within the errors that the notes give.
