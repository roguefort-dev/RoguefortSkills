# Signal moved to another frequency

Problem: Multiply each complex sample by the cosine and sine of a phase that grows by a fixed step.

Search words: mixer, nco, frequency shift, recurrence, rotation

## Versions

- **A**: the cosine and sine of the library for each sample
- **B** `opus-072`: one pair of cosine and sine is turned by a fixed angle from sample to sample; its length is set right every 256 samples. Not if the signal runs on for ever without an exact new start.
- **C** `volk-030`: eight pairs side by side, each turned by eight steps; their length is set right every 512 samples. Not if the signal runs on for ever without an exact new start.
- **D** `kfr-027` + `volk-030`: the same, but every 512 samples the pairs begin anew from exact values
- **E** `pffft-005`: the phase is a whole number that wraps by itself; its top bits choose one of 1,024 stored pairs. Not if errors of 0.003 to 0.006 of the signal are too much. Not if errors of 0.0002 of the signal are too much.
- **F** `pffft-005`: the same with 16,384 stored pairs. Not if errors of 0.0002 of the signal are too much.
- **G** `fftw-013` + `pffft-005`: the phase is split: the product of an entry of a table for the high bits and one of a table for the low bits, 256 entries each
- **H** `snes9x-148` + `pffft-005`: 512 stored pairs in 16-bit whole numbers, chosen by the top bits. Not if errors of 0.003 to 0.006 of the signal are too much. Not if errors of 0.0002 of the signal are too much.

## Go straight to

- size: blocks of 64 samples:
  - Compiled for plain x86-64: **F** (`pffft-005`). Gain over A 9.5x, B 2.7x, C 2.7x, D 2.9x, E 0.94x, G 1.62x, H 1.55x.
    - If errors of 0.0002 of the signal are too much: **G** (`fftw-013` + `pffft-005`). Gain over A 5.8x, B 1.69x, C 1.66x, D 1.79x.
  - Compiled with AVX-512 allowed: **H** (`snes9x-148` + `pffft-005`). Gain over A 10x, B 3.7x, C 3.4x, D 3.3x, E 1.12x, F 1.20x, G 1.97x.
    - If errors of 0.003 to 0.006 of the signal are too much: **F** (`pffft-005`). Gain over A 8.6x, B 3.1x, C 2.8x, D 2.8x, G 1.64x.
      - If errors of 0.0002 of the signal are too much: **G** (`fftw-013` + `pffft-005`). Gain over A 5.3x, B 1.87x, C 1.73x, D 1.69x.
- size: blocks of 1,000 samples or more: **E** (`pffft-005`). Gain over A 11-13x, B 3.1-3.4x, C 1.08-1.45x, D 1.11-1.55x, F 1.05-1.15x, G 1.84-1.91x, H 0.96-1.83x.
  - If errors of 0.003 to 0.006 of the signal are too much: **F** (`pffft-005`). Gain over A 9.5-12x, B 2.7-3.1x, C 0.94-1.38x, D 0.96-1.48x, G 1.62-1.76x.
    - If errors of 0.0002 of the signal are too much: **D** (`kfr-027` + `volk-030`). Gain over A 8.2-9.9x, B 2.0-3.1x, C 0.94-0.98x, G 1.19-1.73x.
- Anything else: **D** (`kfr-027` + `volk-030`), the best over all measured cases without special needs. Gain over A 3.1-9.9x.

## Notes

- See the path `sum-of-many-sine-components` if many waves are added up.
- See the path `wave-read-at-a-moving-phase` if the wave is any stored cycle and is blended between two entries.
- See the path `tone-of-many-equal-harmonics` if a tone is made of many equally strong waves.
- Largest error, of the size of a sample: A less than a millionth, D about 0.000003, G 0.00005, F 0.0002, E 0.003, H 0.006.
- B and C drift: after 20,000 samples B was off by 0.0005 and C by 0.00003, and it grows with the length.
- The table of F has 128 KB. It was in the cache here; a program that needs the cache for other data pays for it.
- Not exactly the same result: within the errors that the notes give.
