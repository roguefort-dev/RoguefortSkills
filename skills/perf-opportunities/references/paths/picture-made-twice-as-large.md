# Picture made twice as large

Problem: Make a picture twice as large in both directions; new pixels are the mean of two neighbours.

Search words: upsample, chroma, interpolation, avg, half-pel

## Versions

- **A**: all rows are made twice as wide into a buffer, then the rows between them are computed at full width
- **B** `dav1d-061`: a wide row goes straight to the output, and the row between is computed from the two wide rows there. Not if the output lies in memory that is slow to read, such as memory of a graphics card.
- **C** `libjxl-093`: the rows between are computed first at half width into a buffer for the whole picture, then all rows are made wide
- **D** `libjxl-093` + `dav1d-061`: the same, but one row at a time with a buffer of one row

## Go straight to

- size: any:
  - Compiled for plain x86-64: **B** (`dav1d-061`). Gain over A 1.42-1.69x, C 1.16-1.42x, D 1.04-1.22x.
    - If the output lies in memory that is slow to read, such as memory of a graphics card: **D** (`libjxl-093` + `dav1d-061`). Gain over A 1.17-1.58x, C 1.11-1.34x.
  - Compiled with AVX-512 allowed: **D** (`libjxl-093` + `dav1d-061`). Gain over A 1.05-1.68x, B 0.78-1.00x, C 1.07-1.39x. Slower than B in "64 x 64: ns per output value" (compiled with AVX-512).

## Notes

- See the path `picture-at-another-size` if the new pixels are weighted 1/4 and 3/4, or the factor is another one.
- Not exactly the same result: within rounding, if the mean of two values is not exact.
