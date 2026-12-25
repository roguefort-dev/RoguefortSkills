# Several filters one after another

Problem: Send a list of items through several filters; each filter drops some of them.

Search words: in-place, loop fusion

## Versions

- **A**: a dropped item is replaced by null, each filter skips nulls, and the nulls are removed at the end
- **B** `envoy-011`: each filter moves the items that stay to the front
- **C** `envoy-011` + `duckdb-095`: the same without a branch: each item is written, and the counter moves on only if it stays
- **D** `ffmpeg-054`: the items stay where they are; each filter shortens a list of their numbers
- **E**: all filters are asked for an item before the next item is looked at. Not if a filter must know what the earlier ones left of other items.

## Go straight to

- size: items of 8 bytes, such as pointers: **C** (`envoy-011` + `duckdb-095`). Gain over A 1.19-12x, B 1.01-5.7x, D 1.51-6.5x, E 0.94-5.6x.
- size: items of 64 bytes; rate: each filter keeps half: **C** (`envoy-011` + `duckdb-095`). Gain over A 2.5-5.3x, B 1.31-1.80x, D 1.36-2.2x, E 1.34-1.83x.
- size: items of 64 bytes; rate: each filter keeps 90% to 98%: **E**. Gain over A 1.05-2.9x, B 1.21-2.0x, C 0.89-2.0x, D 1.35-1.86x. Slower than C in "1000 items of 64 bytes, 8 passes, each keeps 90%" (compiled with AVX-512).
  - If a filter must know what the earlier ones left of other items: **B** (`envoy-011`). Gain over A 0.79-2.4x, C 0.73-1.02x, D 0.90-1.23x. Slower than A in "1000 items of 64 bytes, 3 passes, each keeps 98%" (compiled for plain x86-64), C in "1000 items of 64 bytes, 8 passes, each keeps 90%" (compiled with AVX-512), D in "500000 items of 64 bytes, 8 passes, each keeps 98%" (compiled for plain x86-64).
- Anything else: **C** (`envoy-011` + `duckdb-095`), the best over all measured cases without special needs. Gain over A 0.79-12x. Slower than A in "1000 items of 64 bytes, 3 passes, each keeps 98%" (compiled for plain x86-64).

## Notes

- See the path `filter-several-conditions` if the conditions are comparisons on columns.
- The filters were cheap tests, compiled into the loop. If a filter is a costly call, the number of calls decides, and it is the same in all versions.
- The copy of the list before each call is in all times.
