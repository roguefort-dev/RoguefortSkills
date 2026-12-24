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

- hits: the same parts come again, no writes: **C** (`ppsspp-211`). Gain over A 11-58x, B 11x, D 1.03-1.07x, E 4.0-4.7x, F 3.6-4.0x.
- rate: same parts, a write before every 50th question: **F** (`duckdb-015`). Gain over A 3.0-13x, B 2.6-3.0x, C 2.8-3.2x, D 1.14-1.36x, E 1.14-1.15x.
- rate: same parts, a write before every second question: **E** (`clickhouse-060`). Gain over A 2.2-8.9x, B 1.85-2.2x, C 2.1-2.4x, D 5.7-6.9x, F 0.92-1.11x.
- Anything else: **F** (`duckdb-015`), the best over all measured cases without special needs.

## Notes

- The map needs a greatest size: clear it when it is full.
- C and D gain only from parts that come again. E and F also help with parts that are always new.
- Every way to write into the buffer must reach the kept results, also copies and writes by a device.
