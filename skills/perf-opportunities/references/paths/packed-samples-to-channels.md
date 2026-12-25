# Packed samples to channels

Problem: Turn packed samples of 24 bits, highest byte first, channels one after another, into one array of 32-bit numbers for each channel.

Search words: deinterleave, pcm, big endian, pshufb, int24

## Versions

- **A**: a first pass turns the bytes of the input round, a second one puts them together, with a loop over the channels inside
- **B** `ffmpeg-088`: the bytes are turned first, then one channel is done after the other
- **C** `dolphin-091`: one pass, turned while read, with the loop over the channels inside
- **D** `dolphin-091` + `ffmpeg-088`: one pass for each channel; each byte is written into the result at once
- **E** `dolphin-091` + `ffmpeg-088` + `ffmpeg-142`: one pass for each channel; the number is put together in a local variable and written once
- **F** `dolphin-091` + `ffmpeg-142` + `soundtouch-004`: loops of their own for 1 and 2 channels, one pass for each channel for the rest
- **G** `ffmpeg-170` + `dolphin-162`: one byte shuffle turns, widens and separates the samples of 1 or 2 channels; the other counts go one by one. Not without SSE4.1.

## Go straight to

- shape: 1 or 2 channels; size: blocks of thousands of samples: **G** (`ffmpeg-170` + `dolphin-162`). Gain over A 9.0-27x, B 6.7-19x, C 6.0-19x, D 3.7-12x, E 3.4-10x, F 0.97-10x.
  - Without SSE4.1: **F** (`dolphin-091` + `ffmpeg-142` + `soundtouch-004`). Gain over A 2.3-13x, B 1.78-10x, C 1.53-9.0x, D 1.19-5.3x, E 1.01-4.8x.
- shape: 2 channels; size: blocks of about 64 samples:
  - Compiled for plain x86-64: **G** (`ffmpeg-170` + `dolphin-162`). Gain over A 8.3x, B 6.6x, C 5.6x, D 4.2x, E 3.7x, F 3.6x.
    - Without SSE4.1: **F** (`dolphin-091` + `ffmpeg-142` + `soundtouch-004`). Gain over A 2.3x, B 1.83x, C 1.56x, D 1.18x, E 1.03x.
  - Compiled with AVX-512 allowed: **F** (`dolphin-091` + `ffmpeg-142` + `soundtouch-004`). Gain over A 13x, B 10x, C 9.3x, D 5.7x, E 5.3x, G 1.53x.
- shape: 6 channels: **F** (`dolphin-091` + `ffmpeg-142` + `soundtouch-004`). Gain over A 2.2-2.7x, B 1.81-2.1x, C 1.45-1.72x, D 1.10-1.19x, E 1.00x, G 1.51-1.79x.
- Anything else: **F** (`dolphin-091` + `ffmpeg-142` + `soundtouch-004`), the best over all measured cases without special needs. Gain over A 2.2-13x.

## Notes

- See the path `channels-to-packed-bytes` for the way back.
- See the path `sums-for-each-channel` if the samples of each channel are added up.
- The first two versions change the input in place.
