# Marks on overlapping ranges

Problem: Set a flag on every item of many ranges that overlap.

Search words: difference array, sweep, interval, coverage

## Versions

- **A**: each range sets the flag of its items one by one
- **B** `harfbuzz-012`: ranges longer than 255 items are left out. Not if an item without its flag makes the result wrong.
- **C** `kafka-011`: plus one where a range begins, minus one behind its end; one sweep with a running sum sets the flags
- **D**: the farthest end is noted for each start; one sweep sets the flags

## Go straight to

- shape: ranges of a few items; size: together longer than the list of items: **C** (`kafka-011`). Gain over A 1.53-7.2x, B 1.95-7.3x, D 1.03-1.28x.
- shape: ranges of a few items; size: together about as long as the list of items: **A**. Gain over B 1.00-1.01x, C 0.97-1.16x, D 1.01-1.27x.
- shape: ranges of many items, but in a list of thousands not all of them half of the list or longer: **C** (`kafka-011`). Gain over A 7.5-287x, B 1.06-45x, D 1.02-1.26x.
- shape: every range covers at least half of thousands of items: **B** (`harfbuzz-012`). Gain over A 784-1878x, C 1.53-3.0x, D 1.81-4.1x.
  - If an item without its flag makes the result wrong: **C** (`kafka-011`). Gain over A 425-901x, D 1.16-1.38x.
- Anything else: **C** (`kafka-011`), the best over all measured cases without special needs. Gain over A 0.86-901x. Slower than A in "100000 items, 20000 ranges of 2 to 6, ns per range" (compiled for plain x86-64).

## Notes

- See the path `how-often-each-position-is-covered` if the number of ranges over each position is wanted.
- See the path `classes-of-bytes-from-ranges` if items covered by the same ranges must be found as one class.
- With a sweep, no flag can be read before all ranges are known.
