# History of changing values

Problem: At the start of each round, make the previous value of every item equal to its current one; some of the items have changed.

Search words: double buffering, dirty

## Versions

- **A**: all values are copied
- **B** `bevy-031`: each value and each copy has a stamp; a value is copied if it is newer than its copy
- **C** `sqlite-157`: value and copy are compared, and written only if they differ
- **D** `pebble-041`: one bit for each item that has changed; only these are copied
- **E** `haproxy-068` + `pebble-041`: both arrays are swapped, and the items marked by the bits are carried over

## Go straight to

- hits: up to about 10% of the values changed:
  - Compiled for plain x86-64: **E** (`haproxy-068` + `pebble-041`). Gain over A 1.20-371x, B 1.86-115x, C 1.57-481x, D 0.94-1.41x.
  - Compiled with AVX-512 allowed: **D** (`pebble-041`). Gain over A 1.29-280x, B 1.98-64x, C 1.33-181x, E 0.83-1.17x. Slower than E in "500000 values, 1% change" (compiled with AVX-512).
- hits: half of the values or more changed: **A**. Gain over B 1.10-1.42x, C 1.01-2.9x, D 1.08-1.36x, E 1.06-1.38x.
- Anything else: **D** (`pebble-041`), the best over all measured cases without special needs. Gain over A 0.73-280x. Slower than A in "500000 values, 50% change" (compiled with AVX-512).

## Notes

- See the path `writes-that-may-change-nothing` if a single value is stored and the question is whether the store can be left out.
- The bits work only if every write to a value also sets its bit.
- C: compare floats by their bits, because 0 and -0 count as equal otherwise.
