# Rank of each window

Problem: Give the median, or another rank, of the window around each pixel of a picture with 8-bit values.

Search words: median filter, sliding window, sorting network, denoise

## Versions

- **A**: the values of each window are sorted
- **B**: the values of each window are put in order only until the wanted place is right (quick select)
- **C** `libvips-006`: a table with 256 counters for the window; at the next pixel one column is taken out and one put in, and the counters are added up until the rank is reached
- **D** `libvips-006`: the same with 16 more counters for groups of 16 values: these are added up first, then the ones of one group
- **E** `ffmpeg-075`: a fixed chain of minimum and maximum over the values of the window, for 32 pixels at a time

## Go straight to

- size: windows of 3 x 3 or 5 x 5: **E** (`ffmpeg-075`). Gain over A 6.3-146x, B 9.8-154x, C 2.5-134x, D 1.50-67x.
- size: windows of 11 x 11 or larger: **D** (`libvips-006`). Gain over A 14-92x, B 5.6-22x, C 1.18-1.76x.
- Anything else: **D** (`libvips-006`), the best over all measured cases without special needs. Gain over A 2.2-92x.

## Notes

- See the path `median-of-the-last-samples` if the window slides along one row of samples.
- See the path `sliding-window-minimum` if the smallest value of each window over a list is wanted.
- The counters suit values of 8 bits. The chain of minimum and maximum grows much faster than the window, is written for one size, and needs rows of at least 32 pixels.
- In a build with AVX2 or AVX-512, align the rows of the chain of minimum and maximum to a cache line (64 bytes): when they lay across lines, a window of 5 x 5 took clearly longer.
