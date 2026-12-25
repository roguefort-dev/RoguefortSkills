# Extremes of a recording for each pixel

Problem: Draw a long recording: find the smallest and the largest sample of the span behind each pixel.

Search words: waveform, peak, downsample, pyramid

## Versions

- **A**: all samples of the span, one after the other
- **B**: all samples of the span, 16 at a time in vector registers
- **C** `supercollider-033`: smallest and largest value of each group of 256 samples are stored; a pixel joins its whole groups and searches the samples at both ends. Not if the recording is drawn only once, or most of it changes between two pictures.
- **D** `duckdb-015` + `filament-108`: stored extremes in levels of 16, 256, 4,096 and 65,536 samples; a pixel climbs up and down again. Not if the recording is drawn only once, or most of it changes between two pictures.
- **E**: stored extremes of 1, 2, 4, 8 ... groups of 256 from each group on; two of them that overlap cover all whole groups of a pixel. Not if the recording is drawn only once, or most of it changes between two pictures.

## Go straight to

- size: about 50 samples for a pixel: **B**. Gain over A 2.3-2.7x, C 1.14-1.17x, D 1.38-1.39x, E 1.14-1.20x.
- size: 700 or more samples for a pixel: **D** (`duckdb-015` + `filament-108`). Gain over A 18-100x, B 2.7-13x, C 1.48-2.0x, E 1.34-2.1x.
  - If the recording is drawn only once, or most of it changes between two pictures: **B**. Gain over A 6.7-7.7x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 2.3-7.7x.

## Notes

- C takes the least memory and is the fastest to make and to repair after an edit. E is dear to repair, because long spans overlap every edited place.
- After an edit, repair the groups it touches. The time to make the stored values is not in the gains.
- Samples that are no numbers (NaN) are passed over by all versions.
- D has many short loops. At about 3,000 samples for a pixel, a single picture after other work can take twice as long as with E.
- Not exactly the same result: within the sign of a zero.
