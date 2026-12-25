# Segments with equal settings

Problem: Filter the samples along an edge in segments of four, where each segment has its own limit and zero means no filter.

Search words: deblocking, loop filter, video

## Versions

- **A**: sample by sample; the limit is looked up for each
- **B**: a call of the kernel for four samples for each segment whose limit is not zero
- **C** `ffmpeg-008`: 2 or 4 neighbours with equal limits are joined into one call of a wider kernel
- **D** `ffmpeg-008`: whole runs of equal limits are found first, then cut into the widest kernels
- **E** `dav1d-050`: the whole row in wide vectors, with a vector that holds a limit for each sample. Not if the filter exists only as a function with one limit for each call.
- **F** `dav1d-050`: the same, but four segments whose limits are all zero are left out. Not if the filter exists only as a function with one limit for each call.

## Go straight to

- shape: a new limit after every 1 to 4 segments: **F** (`dav1d-050`). Gain over A 4.3-13x, B 2.6-3.7x, C 2.7-4.0x, D 2.6-4.6x, E 0.96-1.77x.
  - If the filter exists only as a function with one limit for each call: **B**. Gain over A 1.67-4.3x, C 0.91-1.31x, D 0.88-1.27x. Slower than D in "runs of 2 to 4, 80 percent zero: ns per segment" (compiled for plain x86-64).
- shape: runs of 4 to 32 segments with equal limits: **F** (`dav1d-050`). Gain over A 6.0-12x, B 2.7-3.5x, C 1.06-1.82x, D 1.84-2.5x, E 1.01-2.8x.
  - If the filter exists only as a function with one limit for each call: **C** (`ffmpeg-008`). Gain over A 4.2-10x, B 1.76-2.6x, D 1.12-2.1x.
- Anything else: **C** (`ffmpeg-008`), the best over all measured cases without special needs. Gain over A 1.35-10x.

## Notes

- C, E and F were timed with rows whose number of segments is divisible by 4. Any other row needs an end of its own.
- The copy that restores the picture before each call is in all times; it is small.
