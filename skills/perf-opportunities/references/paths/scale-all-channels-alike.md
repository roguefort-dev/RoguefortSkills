# Scale all channels alike

Problem: Turn bytes into floats with a factor and an offset for each channel, for pictures whose number of channels is known at run time.

Search words: normalize, specialization

## Versions

- **A**: for each pixel an inner loop over the channels
- **B** `soundtouch-004`: a loop of its own for 1, 3 and 4 channels, chosen once for a picture; other counts take the general loop
- **C**: the factors and offsets are written eight times one after the other, and the loop goes along pixels and this list together
- **D** `libvips-061`: one test for a picture whether all factors and all offsets are equal; then one loop over all values without channels. Not if the channels have different factors or offsets.

## Go straight to

- shape: one channel: **B** (`soundtouch-004`). Gain over A 7.2-17x, C 1.74-5.0x, D 0.72-1.06x. Slower than D in "1 channels, runs of 16" (compiled with AVX-512).
- shape: three channels: **D** (`libvips-061`). Gain over A 4.8-13x, B 1.85-3.6x, C 1.27-3.7x.
  - If the channels have different factors or offsets:
    - Compiled for plain x86-64: **C**. Gain over A 3.3-3.9x, B 2.3-2.8x.
    - Compiled with AVX-512 allowed: **B** (`soundtouch-004`). Gain over A 5.6-6.1x, C 1.51-1.88x.
- shape: four or five channels: **D** (`libvips-061`). Gain over A 4.6-13x, B 1.51-13x, C 1.13-1.93x.
  - If the channels have different factors or offsets: **C**. Gain over A 3.4-11x, B 0.99-8.9x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 2.8-11x.

## Notes

- See the path `channels-to-packed-bytes` for the opposite way.
- See the path `sums-for-each-channel` if the samples of each channel are added up.
- D needs the rows without gaps between the pixels.
- With five channels B is the general loop, since it has no loop for this count.
- Decide once before the rows, not in each row.
- The list of C needs room for eight times the number of channels.
