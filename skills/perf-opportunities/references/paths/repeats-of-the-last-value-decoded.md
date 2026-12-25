# Repeats of the last value decoded

Problem: Decode a stream in which a token means "the last value again, n times"; store the values or add them to the last output.

Search words: rle, run-length, parquet, memset

## Versions

- **A**: the last value comes from a window of the last 64 values, which is written for each value
- **B** `libjxl-001`: the last value and a counter; a new token is read when the counter is at zero, and a select takes the value
- **C** `jpegturbo-010`: the counter is tested first, and a value of a run is given out before anything else is touched
- **D** `ffmpeg-025` + `ffmpeg-092`: a token with a run writes the whole run in one step
- **E** `sqlite-098`: a loop without any test for runs, chosen before. Not if the stream does not say before that it has no runs.

## Go straight to

- hits: no token means a run: **E** (`sqlite-098`). Gain over A 2.2-13x, B 1.66-8.2x, C 3.4-22x, D 1.44-6.6x.
  - If the stream does not say before that it has no runs: **D** (`ffmpeg-025` + `ffmpeg-092`). Gain over A 1.51-2.2x, B 1.11-1.34x, C 2.3-3.3x.
- hits: one token in three is a run of 1 to 4: **A**. Gain over B 0.91-0.95x, C 1.08-1.14x, D 1.17-1.25x.
- hits: one token in eight is a run of 4 to 12: **B** (`libjxl-001`). Gain over A 1.17-1.20x, C 1.25-1.39x, D 0.93-1.01x.
- hits: long runs of 16 values or more: **D** (`ffmpeg-025` + `ffmpeg-092`). Gain over A 3.3-11x, B 1.74-6.2x, C 1.04-3.2x.
- Anything else: **D** (`ffmpeg-025` + `ffmpeg-092`), the best over all measured cases without special needs. Gain over A 0.80-11x. Slower than A in "1 in 3 a run of 1 to 4, stored: ns per value" (compiled with AVX-512).

## Notes

- See the path `presence-runs-of-a-column` if runs of present and missing rows are written.
- See the path `flags-stored-as-runs-to-a-bitmap` if the runs hold flags of one bit.
- D has to compare the length of a run with the room that is left in the output before it writes.
- A to C take a run of length 0 for an endless one as they are written here: refuse such a token, or test for it.
- B to D know the last value only. If a token can copy from farther back, the window has to be written, too.
- With many short runs A and B are nearly alike: keep what you have.
