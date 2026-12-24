# Bounds of a range asked again

Problem: Find the smallest and largest index in a part of an index buffer before each draw; parts often come again and the buffer is sometimes written.

## Versions

- **A**: every part is read again, one number after the other
- **B**: the same loop, compiled for wide vectors. Needs AVX2.
- **C** `ppsspp-211`: results are kept in a hash map under start and length; a write to the buffer drops them all
- **D** `ppsspp-211`: the same, but a write drops only the parts that contain the written place
- **E** `clickhouse-060`: bounds of each block of 256 numbers are kept; a write makes its block unknown; only the ends of a part are read
- **F** `duckdb-015`: a tree of bounds with 16 children for each node, repaired at each write

## Go straight to

- hits: the same parts come again, no writes: **C** (`ppsspp-211`). Gain over A 11-52x, B 9.9-11x, D 0.97-1.05x, E 4.0-4.1x, F 3.6x.
- hits: parts that never come again, no writes: **F** (`duckdb-015`). Gain over A 2.4-10x, B 2.1-2.4x, C 2.4-2.6x, D 2.4-2.6x, E 0.99-1.02x.
- rate: same parts, a write before every 50th question: **F** (`duckdb-015`). Gain over A 3.0-13x, B 2.6-3.0x, C 2.7-3.1x, D 1.14-1.34x, E 1.11-1.13x.
- rate: same parts, a write before every second question: **E** (`clickhouse-060`). Gain over A 2.2-9.6x, B 1.87-2.1x, C 2.1-2.4x, D 5.9-7.2x, F 0.93-1.12x.
- Anything else: **F** (`duckdb-015`), the best over all measured cases without special needs.

## Notes

- The map needs a greatest size: clear it when it is full.
- C and D gain only from parts that come again. E and F also help with parts that are always new.
- Every way to write into the buffer must reach the kept results, also copies and writes by a device.
