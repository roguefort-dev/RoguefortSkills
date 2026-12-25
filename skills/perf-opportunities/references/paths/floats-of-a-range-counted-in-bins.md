# Floats of a range counted in bins

Problem: Count how many 32-bit floats fall into each of 256 bins of equal width; values outside of the range and NaN are left out.

Search words: histogram, float to int, saturating, clamp, bucket

## Versions

- **A**: each value is turned into the number of its bin by a conversion that is safe for all values; then the value is compared with the range
- **B**: the value is compared with the range first; then the plain conversion instruction
- **C** `luajit-067`: the plain conversion instruction for every value; what does not fit becomes a number that fails the one test of the bin
- **D** `cmsisdsp-031`: minimum and maximum instructions limit the value to one place before the first and one behind the last bin; then the plain conversion and no test; the two spare places are cleared at the end
- **E** `cmsisdsp-031` + `netty-104`: the same in two loops: the places of 1,024 values, then the counting

## Go straight to

- hits: up to about a third of the values lie outside: **E** (`cmsisdsp-031` + `netty-104`). Gain over A 2.9-9.3x, B 1.48-8.2x, C 1.78-15x, D 1.31-2.1x.
- hits: nearly all values lie outside: **D** (`cmsisdsp-031`). Gain over A 4.2-4.4x, B 4.2-4.8x, C 1.43-1.75x, E 1.14-1.31x.
- Anything else: **E** (`cmsisdsp-031` + `netty-104`), the best over all measured cases without special needs. Gain over A 2.9-9.3x.

## Notes

- See the path `values-counted-in-equal-bins` if no value lies outside, or a value on an edge must be put right.
- See the path `float-to-table-index` if values outside count for the first and the last entry.
- See the path `bytes-counted-into-uneven-bins` if the values are bytes.
- D and E: the maximum with 0 must give 0 for NaN. With the x86 instruction this depends on the order of the two operands.
- C was measured on x86, where a value that does not fit becomes the smallest whole number. On processors that turn NaN into 0, such as ARM, C would count NaN in the first bin.
- Not exactly the same result: within rounding at the edges: C to E may drop a value just below the upper end that A and B count; D and E may also put a value just below an edge between two bins into the next bin.
