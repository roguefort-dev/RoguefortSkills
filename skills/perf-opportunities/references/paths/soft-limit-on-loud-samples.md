# Soft limit on loud samples

Problem: Bend loud samples of a signal: up to a knee they stay, above it a curve bends them, and above a limit they get a fixed level.

Search words: compressor, soft clip, waveshaper

## Versions

- **A**: two branches for each sample, then the sign is put back by a third one
- **B**: the curve as one division and products instead of two divisions, with the same branches; the sign is copied
- **C** `ffmpeg-075`: all three results are computed, and masks from the comparisons choose one
- **D** `duckdb-095` + `zstd-081`: all three results are computed, and ordinary selects choose one
- **E** `ffmpeg-075` + `ppsspp-086`: 16 samples are tested together: if none is above the knee they are copied, else they go through the masks
- **F** `libvips-033`: a table of the curve with 1,024 steps, and a blend of two neighbours. Not exact.

## Go straight to

- rate: at most 5% of the samples are above the knee, and these stand close together: **E** (`ffmpeg-075` + `ppsspp-086`). Gain over A 1.73-8.4x, B 1.29-4.4x, C 1.29-3.8x, D 1.25-4.2x, F 8.5-33x.
- rate: half of the samples or more are above the knee: **C** (`ffmpeg-075`). Gain over A 1.34-14x, B 1.00-1.14x, D 0.91-1.11x, E 1.07-1.17x, F 4.6-13x.
- Anything else: **E** (`ffmpeg-075` + `ppsspp-086`), the best over all measured cases without special needs. Gain over A 1.16-12x.

## Notes

- The compiler makes lanes of B, C and D for every processor, and of A too when AVX-512 is allowed. Then B, C and D differ little.
- E needs a way for the samples left over when a block is no multiple of 16.
- A turns a negative zero into a positive one, the others keep it.
- Loud samples that are spread singly leave few groups of 16 without one, so E gains less there. That was not measured.
- Measured without NaN. F turns a NaN into the fixed level, the others keep it.
- Not exactly the same result: within an error of 0.0000001 of full scale; the table within 0.0000005.
