# Repeats in a generated sequence

Problem: Find all values that a generator gives more than once.

Search words: duplicates, collections

## Versions

- **A**: all values are stored and sorted, and neighbours are compared
- **B** `xxhash-001`: the generator runs twice: first small counters under a hash mark the slots that were hit more than once, then only the values of such slots are stored, sorted and compared. Not if the sequence cannot be made a second time.
- **C**: all values go into a hash set that also marks which ones came twice. Takes more memory.

## Go straight to

- size: up to about 100,000 values; use: a value is made in about a nanosecond: **C**. Gain over A 1.05-1.86x, B 1.14-1.56x.
  - If memory is tight: **B** (`xxhash-001`). Gain over A 0.83-1.50x. Slower than A in "1000 items, 1 in 100 repeats an earlier one, cheap generator" (compiled for plain x86-64).
    - If the sequence cannot be made a second time: **A**.
- size: any; use: a value costs tens of nanoseconds: **A**. Gain over B 1.76-1.93x, C 0.95-1.50x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `distinct-values-of-many-lists` if each value is wanted once and the lists are sorted.
- Bytes for each value: A 8; B 2 for the counters and 8 for each suspect, together about 3 if repeats are rare and 6 if every second value is one; C 32 to 42.
- B is the version for sequences that do not fit into memory. It makes every value twice: with a costly generator it took about twice as long as A. With a cheap one it was ahead of A where repeats are rare, and about equal where every second value is one.
- A filter that is too small makes nearly every value a suspect. Here it had 2 bytes for each value.
