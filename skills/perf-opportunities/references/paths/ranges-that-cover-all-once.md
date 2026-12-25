# Ranges that cover all once

Problem: Say whether a list of ranges in any order covers every position exactly once.

Search words: interval, validation, xor

## Versions

- **A**: an ordered map with +1 at each start and -1 at each end, and a walk over all positions
- **B**: the same map, and a walk over its entries only
- **C**: a counter for each position, raised by a loop over each range, then all counters are tested
- **D** `libjxl-017`: an array with one place for each position gets +1 at each start and -1 at each end; the running sum must always be 1
- **E** `kafka-011`: the ranges are sorted by their start; each one must start where the last one ended

## Go straight to

- shape: a few positions for each range, many ranges: **D** (`libjxl-017`). Gain over A 31-69x, B 26-65x, C 1.62-4.4x, E 3.3-7.8x.
- shape: at least a hundred positions for each range, or only a handful of ranges: **E** (`kafka-011`). Gain over A 10-8968x, B 3.9-9.9x, C 1.50-6772x, D 1.06-5245x.
- Anything else: **E** (`kafka-011`), the best over all measured cases without special needs. Gain over A 8.9-8968x.

## Notes

- See the path `how-often-each-position-is-covered` if the counts themselves are wanted.
- In E empty ranges must be left out first. D writes one place behind the last position.
- Ranges that reach past the end must be refused before: A does not see them, and C and D write past the array.
