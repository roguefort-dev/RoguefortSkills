# Median of the last samples

Problem: Give the median of the last n samples after each new sample.

Search words: running median, sliding window, insertion

## Versions

- **A**: the window is copied and sorted for each sample
- **B** `sqlite-008`: the window is copied, and a selection finds the middle value
- **C** `sqlite-008`: the same with the selection function of the library
- **D** `kfr-011`: a sorted window with the age of each value; the oldest is replaced, and the new one moves to its place step by step
- **E** `kfr-011`: a sorted window and a ring of the samples; two binary searches, and the part between them is moved as one block
- **F** `libvips-006`: counters for each value in two levels; the coarse ones lead to the median. Takes more memory.
- **G** `ffmpeg-075`: a fixed chain of minimum and maximum for five values, for many samples at once. Not if the median is needed after every single sample, before the next one is there.

## Go straight to

- size: a window of 5 samples: **G** (`ffmpeg-075`). Gain over A 77-107x, B 34-41x, C 34-46x, D 25-31x, E 32-41x, F 180-221x.
  - If the median is needed after every single sample, before the next one is there: **D** (`kfr-011`). Gain over A 3.1-3.5x, B 1.33-1.40x, C 1.40-1.47x, E 1.31-1.33x, F 6.5-7.3x.
- size: windows of 31 samples or more: **E** (`kfr-011`). Gain over A 4.7-93x, B 6.0-47x, C 4.3-35x, D 1.47-25x, F 1.53-3.8x.
- Anything else: **E** (`kfr-011`), the best over all measured cases without special needs. Gain over A 2.4-93x.

## Notes

- See the path `rank-of-each-window` if the window lies in a picture and has rows and columns.
- The chain of minimum and maximum exists for small fixed windows only. The counters need whole numbers of about 16 bits.
- NaN has no place in a sorted window: keep it out if the samples are floats.
- For an even n all versions give the upper one of the two middle values.
