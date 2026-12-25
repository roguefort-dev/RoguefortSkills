# Settings tried on a picture

Problem: Find the best of 24 ways to change the three colours of a picture before it is coded, then change the picture that way.

Search words: image compression, entropy, sampling, lossless

## Versions

- **A**: each trial changes the picture in place, measures it, and changes it back
- **B**: each trial writes the changed picture to a second buffer and measures that
- **C** `meshopt-001` + `astcenc-081`: each trial works out the size sample by sample and writes nothing
- **D** `zstd-142` + `meshopt-001`: trials as in C on 2 threads; the smallest size wins, then the lowest number. Needs several free threads.
- **E** `zstd-142` + `meshopt-001`: the same on 8 threads. Needs several free threads.
- **F** `arrow-007` + `meshopt-001`: all settings on a sixteenth of the picture, then the best 4 on all of it. Not exact.
- **G** `meshopt-031` + `meshopt-001`: all settings on an eighth of the picture; the winner is taken. Not exact.
- **H** `x264-007` + `meshopt-001`: the 4 kinds of change on one order of the colours, then only the best 2 kinds on the other 5 orders. Not exact.

## Go straight to

- size: about 16,000 pixels: **G** (`meshopt-031` + `meshopt-001`). Gain over A 9.1-13x, B 9.4-15x, C 6.4-6.7x, D 7.4-8.0x, E 6.1-6.7x, F 1.75-1.85x, H 4.1-4.4x.
  - If the result must be exact:
    - Compiled for plain x86-64: **E** (`zstd-142` + `meshopt-001`). Gain over A 1.48x, B 1.53x, C 1.10x, D 1.31x.
      - On one thread: **C** (`meshopt-001` + `astcenc-081`). Gain over A 1.35x, B 1.39x.
    - Compiled with AVX-512 allowed: **C** (`meshopt-001` + `astcenc-081`). Gain over A 2.1x, B 2.4x, D 1.16x, E 1.05x.
- size: about 500,000 pixels: **G** (`meshopt-031` + `meshopt-001`). Gain over A 7.0-11x, B 7.5-11x, C 5.0-5.4x, D 3.0-3.5x, E 1.73-2.2x, F 1.33-1.57x, H 3.3-3.6x.
  - If the result must be exact: **E** (`zstd-142` + `meshopt-001`). Gain over A 3.4-6.0x, B 3.6-6.2x, C 2.5-3.0x, D 1.46-1.91x.
    - On one thread: **C** (`meshopt-001` + `astcenc-081`). Gain over A 1.32-2.0x, B 1.42-2.1x.
- Anything else: **C** (`meshopt-001` + `astcenc-081`), the best over all measured cases without special needs. Gain over A 1.32-2.1x.

## Notes

- See the path `scale-of-decimal-floats` for the same idea with columns of floats.
- See the path `pieces-of-work-on-several-threads` if the trials are short and separate, or some of them never win.
- On all test pictures, also one with a grey upper third, F, G and H found a setting as good as the best. A sample from one place only can mislead: take it in pieces from all over the picture.
- The times hold the copy of the input, which is the same for all.
- Not exactly the same result: within the choice of the setting: F, G and H can miss the best one, so the coded picture may be larger; it stays correct.
