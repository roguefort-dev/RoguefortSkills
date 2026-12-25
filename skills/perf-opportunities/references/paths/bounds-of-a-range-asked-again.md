# Bounds of a range asked again

Problem: Find the smallest and largest index in a part of an index buffer before each draw; parts often come again and the buffer is sometimes written.

Search words: min/max, dirty flag

## Versions

- **A**: every part is read again, one number after the other
- **B**: the same loop, compiled for wide vectors. Needs AVX2.
- **C** `ppsspp-211`: results are kept in a hash map under start and length; a write to the buffer drops them all
- **D** `ppsspp-211`: the same, but a write drops only the parts that contain the written place
- **E** `clickhouse-060`: bounds of each block of 256 numbers are kept; a write makes its block unknown; only the ends of a part are read
- **F** `duckdb-015`: a tree of bounds with 16 children for each node, repaired at each write

## Go straight to

- hits: the same parts come again, no writes: **D** (`ppsspp-211`). Gain over A 30-151x, B 29-30x, C 1.03-1.06x, E 11-12x, F 9.9-10x.
- hits: parts that never come again, no writes: **E** (`clickhouse-060`). Gain over A 2.3-10x, B 2.1-2.3x, C 2.2-2.4x, D 2.2-2.4x, F 0.99-1.01x.
- rate: same parts, a write before every 50th question: **F** (`duckdb-015`). Gain over A 2.9-13x, B 2.6-3.0x, C 2.6-2.9x, D 0.96-1.11x, E 1.12-1.14x.
- rate: same parts, a write before every second question: **E** (`clickhouse-060`). Gain over A 2.2-9.3x, B 1.89-2.2x, C 1.98-2.2x, D 5.5-7.2x, F 0.97-1.13x.
- Anything else: **F** (`duckdb-015`), the best over all measured cases without special needs. Gain over A 2.2-14x.

## Notes

- The map needs a greatest size: clear it when it is full.
- C and D gain only from parts that come again. E and F also help with parts that are always new.
- Every way to write into the buffer must reach the kept results, also copies and writes by a device.
