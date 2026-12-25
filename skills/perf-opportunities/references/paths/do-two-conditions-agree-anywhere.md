# Do two conditions agree anywhere

Problem: Two conditions each cut the line of versions into ranges that are true or false. Tell whether some version makes both true.

Search words: bisect, intersection, monotonic, version range

## Versions

- **A**: all pairs of ranges are intersected, the common true parts are collected, then their number is tested
- **B** `nats-024` + `curl-014`: all pairs, and the function returns at the first common true part
- **C** `redis-038` + `nats-024`: the same, but the outcome is tested before the bounds, so false ranges are skipped at once
- **D** `kafka-011` + `nats-024`: one walk through both sorted lists; the range that ends first moves on
- **E** `kafka-011` + `redis-038` + `nats-024`: the same walk, false ranges are skipped without comparing bounds
- **F** `embree-003` + `kafka-011` + `redis-038` + `nats-024`: the lowest and highest true version of each condition are stored and compared first, then that walk

## Go straight to

- size: 2 to 4 ranges: **F** (`embree-003` + `kafka-011` + `redis-038` + `nats-024`). Gain over A 2.9-22x, B 1.25-4.9x, C 0.85-1.78x, D 1.23-5.1x, E 0.84-1.63x. Slower than C in "lists, 2 ranges, 50% true, any" (compiled for plain x86-64), E in "lists, 4 ranges, 50% true, any" (compiled with AVX-512).
- size: 16 ranges or more; hits: up to half of the ranges are true: **F** (`embree-003` + `kafka-011` + `redis-038` + `nats-024`). Gain over A 3.0-69x, B 2.5-34x, C 2.1-6.3x, D 1.12-17x, E 0.98-1.95x.
- size: 64 ranges or more; hits: nearly all ranges are true:
  - Compiled for plain x86-64: **D** (`kafka-011` + `nats-024`). Gain over A 909-1167x, B 3.3-3.5x, C 1.94-2.2x, E 0.71-1.24x, F 0.96-1.17x. Slower than E in "lists, 64 ranges, 90% true, any" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **E** (`kafka-011` + `redis-038` + `nats-024`). Gain over A 777-1864x, B 2.8-5.3x, C 1.81-2.8x, D 0.81-1.56x, F 0.98-1.42x. Slower than D in "numbers, 64 ranges, 90% true, any" (compiled with AVX-512).
- Anything else: **F** (`embree-003` + `kafka-011` + `redis-038` + `nats-024`), the best over all measured cases without special needs. Gain over A 2.9-1314x.

## Notes

- The walk needs ranges that are sorted and do not overlap.
- The bounds of F are made together with the condition, outside of the measured time; make them again when it changes.
