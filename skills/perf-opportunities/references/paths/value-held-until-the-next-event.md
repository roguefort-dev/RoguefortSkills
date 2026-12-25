# Value held until the next event

Problem: Hold a random value for a random number of samples, then draw the next one; write it, or multiply an input by it, in blocks of 64 samples.

Search words: sample and hold, noise, lfo, audio, countdown

## Versions

- **A**: for each sample a test whether the time is over, and a countdown
- **B**: the same without a branch: a condition chooses between the present and the next value
- **C** `ffmpeg-025` + `mesen2-047`: the length of the run up to the next event or the end of the block is computed; one inner loop writes exactly this many samples
- **D** `ppsspp-170`: the same runs, but always 8 samples are written at once, also beyond the end of the run; the next run writes over them. Not if the 7 places behind the end of the output, and of the input that is read, may not be touched.

## Go straight to

- rate: an event for every 1 to 40 samples: **D** (`ppsspp-170`). Gain over A 1.76-2.7x, B 2.1-8.5x, C 1.58-3.5x.
  - If the 7 places behind the end of the output, and of the input that is read, may not be touched: **A**. Gain over B 0.87-4.3x, C 0.87-1.32x. Slower than B in "an event for every 1.3 samples, value written, 200 voices" (compiled with AVX-512), C in "an event for every 40 samples, gain of an input, 1 voices" (compiled for plain x86-64).
- rate: an event for every 2,000 samples: **D** (`ppsspp-170`). Gain over A 4.8-6.4x, B 25-30x, C 1.11-1.25x.
  - If the 7 places behind the end of the output, and of the input that is read, may not be touched: **C** (`ffmpeg-025` + `mesen2-047`). Gain over A 4.3-5.4x, B 22-26x.
- Anything else: **C** (`ffmpeg-025` + `mesen2-047`), the best over all measured cases without special needs. Gain over A 0.76-5.4x. Slower than A in "an event for every 1.3 samples, value written, 1 voices" (compiled with AVX-512).

## Notes

- See the path `weight-that-is-only-0-or-1` if a gate for each sample tells when the next value is taken.
- Behind the end of the block D leaves up to 7 wrong samples: the next block must write over them, or nobody may read them.
- The lengths of the runs are random. Runs of a fixed length were not timed.
