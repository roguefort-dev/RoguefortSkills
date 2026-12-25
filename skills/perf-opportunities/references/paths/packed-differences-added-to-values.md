# Packed differences added to values

Problem: Decode a packed list of differences, stored in runs of zeros, bytes and 16-bit numbers, multiply them by a factor and add them to a list of values.

Search words: dequantize, sparse gradient, rle, scatter

## Versions

- **A**: the differences are decoded into a new array, and a second loop multiplies and adds
- **B** `duckdb-078`: the same with an array that is kept between the calls
- **C** `duckdb-078` + `croaring-070`: the same with a kept array of 16-bit numbers
- **D** `haproxy-070`: the decoder multiplies and adds each difference itself, and a run of zeros only moves the place on
- **E** `haproxy-070` + `dav1d-024`: the same, but a factor of 0 leaves out the list, and a factor of 1 has a loop without the product

## Go straight to

- use: the factors are rarely 0 or 1: **D** (`haproxy-070`). Gain over A 1.42-6.4x, B 1.15-5.2x, C 1.12-5.0x, E 1.00-1.06x.
- use: many factors are 0 or 1: **E** (`haproxy-070` + `dav1d-024`). Gain over A 1.90-8.7x, B 1.27-7.0x, C 1.35-7.3x, D 0.89-1.52x. Slower than D in "50 values, mostly zeros, half the factors 1, a quarter 0, ns per difference" (compiled for plain x86-64).
- Anything else: **E** (`haproxy-070` + `dav1d-024`), the best over all measured cases without special needs. Gain over A 1.42-8.7x.

## Notes

- See the path `last-of-packed-differences` if only the last few differences of the list are needed.
- Leaving out zeros is right only for finite factors, and a value of -0 stays -0.
- If a run can go past the end of the list, test it: A, B and C drop the rest, while D and E stop with an error or write outside the list.
