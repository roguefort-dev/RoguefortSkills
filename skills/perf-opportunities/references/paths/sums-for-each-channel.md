# Sums for each channel

Problem: Samples of 1 to 5 channels lie in turn in memory; add up each channel over runs of pixels.

Search words: stereo, interleaved, rgb, scanline

## Versions

- **A**: an array of sums; for each pixel a loop over the channels
- **B** `soundtouch-004`: the same loops, compiled for 1, 3 and 4 channels; the version is chosen once for each call
- **C** `ffmpeg-088`: one loop over the pixels for each channel, with a local sum
- **D** `soundtouch-004` + `ffmpeg-088`: compiled for 1, 3 and 4 channels, with a local sum for each channel in one loop

## Go straight to

- size: 1, 3 or 4 channels: **D** (`soundtouch-004` + `ffmpeg-088`). Gain over A 2.4-46x, B 0.87-12x, C 1.00-15x. Slower than B in "8 bits, 1 channels, runs of 64" (compiled with AVX-512).
- size: 5 channels; shape: runs of about 4 pixels of 8 bits: **A**. Gain over B 1.03-1.06x, C 1.12-1.17x, D 1.18-1.26x.
- size: 5 channels; shape: runs of 64 pixels or more of 8 bits: **C** (`ffmpeg-088`). Gain over A 1.43-2.2x, B 1.42-2.0x, D 1.00-1.01x.
- size: 5 channels; shape: runs of 4 to 64 pixels of floats: **C** (`ffmpeg-088`). Gain over A 1.13-2.1x, B 1.15-2.1x, D 0.99-1.04x.
- size: 5 channels; shape: runs of about 4,000 pixels of floats: **A**. Gain over B 1.00x, C 1.23x, D 1.23x.
- Anything else: **D** (`soundtouch-004` + `ffmpeg-088`), the best over all measured cases without special needs. Gain over A 0.79-46x. Slower than A in "8 bits, 5 channels, runs of 4" (compiled with AVX-512).

## Notes

- See the path `scale-all-channels-alike` if the samples are scaled and not added up.
- See the path `channels-to-packed-bytes` if channels in arrays of their own are written as one stream.
- See the path `packed-samples-to-channels` if packed samples are split into one array for each channel.
- Here 5 channels stand for a number without a version of its own: there A and B run the same code, and so do C and D.
- The samples of a channel are added in the same order in all versions, so floats give the same sum too.
