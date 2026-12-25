# Sum of many sine components

Problem: Make a sound out of many sine waves with their own frequency and strength, block by block.

Search words: additive synthesis, oscillator, inverse fft, voice, phase

## Versions

- **A**: the sine of the library for each wave and each value
- **B** `faust-018`: the same, but waves below the limit are left out in this block. Not if quiet waves must not be left out. Not exact.
- **C** `kfr-027`: eight values of a wave at a time; sine and cosine are turned by a fixed angle from step to step, and set anew at each block
- **D** `kfr-027` + `faust-018`: the same without the waves below the limit. Not if quiet waves must not be left out. Not exact.
- **E** `kfr-027` + `haproxy-012`: the same with a list of the waves above the limit, which is made anew every 8 blocks. Not if quiet waves must not be left out. Not exact.
- **F** `pffft-005`: a table of 4,096 sines; the phase is a whole number whose top bits choose the entry. Not exact.
- **G** `pffft-005` + `faust-018`: the same without the waves below the limit. Not if quiet waves must not be left out. Not exact.

## Go straight to

- size: blocks of 64 values: **G** (`pffft-005` + `faust-018`). Gain over A 37-287x, B 10-19x, C 4.6-35x, D 1.91-2.8x, E 1.83-2.4x, F 1.99-16x.
  - If quiet waves must not be left out: **F** (`pffft-005`). Gain over A 14-19x, C 1.98-2.5x.
    - If the result must be exact: **C** (`kfr-027`). Gain over A 7.0-8.2x.
- size: blocks of 512 values: **G** (`pffft-005` + `faust-018`). Gain over A 33-329x, B 13-18x, C 2.2-22x, D 1.07-1.25x, E 1.06-1.23x, F 2.0-22x.
  - If quiet waves must not be left out:
    - Compiled for plain x86-64: **F** (`pffft-005`). Gain over A 14-18x, C 1.13-1.21x.
      - If the result must be exact: **C** (`kfr-027`). Gain over A 12-15x.
    - Compiled with AVX-512 allowed: **C** (`kfr-027`). Gain over A 14-17x, F 0.93-1.12x.
- use: the largest error counts (fewest of full scale): **C** (`kfr-027`). Gain over A 2.2-11x, B 2429-7791x, D 2429-7791x, E 2429-7449x, F 520-2206x, G 2726-8459x.
- Anything else: **C** (`kfr-027`), the best over all measured cases without special needs. Gain over A 7.0-17x.

## Notes

- See the path `sine-and-cosine-of-angles` if the angles have no fixed step.
- See the path `voices-that-fade-after-their-release` if whole voices become silent for good.
- See the path `tone-of-many-equal-harmonics` if all waves are equally strong and lie at whole multiples of one frequency.
- See the path `signal-moved-to-another-frequency` if a signal is multiplied by one wave.
- C, D and E need a frequency that stays the same within a block.
- With E a wave that becomes loud is heard up to 8 blocks late.
- The phase of a wave that is left out must still move on.
- C, D and E take eight values at a time: the length of a block must be a multiple of eight. The sine and cosine of the fixed angle are kept, so make them anew when the frequency changes.
- Not exactly the same result: within the error of each way, which the program prints: C is the most exact; versions that leave out quiet waves lose at most their limit for each wave (1 of 10,000).
