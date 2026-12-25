# Distinct values of many lists

Problem: Join many short lists of 32-bit numbers into one sorted list without repeats.

Search words: union

## Versions

- **A**: each value is looked up in the sorted result and inserted at its place
- **B**: all values go into an ordered tree
- **C** `rocksdb-004`: all values are appended to one array, sorted once, equal neighbours are dropped
- **D** `rocksdb-004`: the same with a stable merge sort
- **E** `rocksdb-004`: every value is written, the place moves on only if it differs from the one before; if all came in rising order, nothing is sorted
- **F** `mold-015`: a hash set keeps the first of each value, then the rest is sorted
- **G** `rocksdb-004` + `croaring-063`: appended and sorted; equal neighbours are found for four values at once by comparing the vector with itself moved by one
- **H** `duckdb-001`: one bit for each number up to the largest, then the set bits are listed

## Go straight to

- shape: values from a range far larger than their number: **C** (`rocksdb-004`). Gain over A 3.2-7.0x, B 2.1-3.9x, D 1.17-1.74x, E 1.03-1.12x, F 2.8-5.8x, G 0.96-1.03x, H 1.85-5337x.
- hits: only about 50 different values; size: 2,000 values or more: **A**. Gain over B 1.37-1.93x, C 0.89-1.03x, D 1.03-1.18x, E 1.00-1.11x, F 1.60-1.65x, G 0.97-1.09x, H 2.3-177x. Slower than C in "200000 values, 50 different ones, ns per value" (compiled with AVX-512).
- shape: all values below about twice their number: **H** (`duckdb-001`). Gain over A 6.6-27x, B 7.0-12x, C 2.3-6.5x, D 3.6-8.2x, E 2.5-6.8x, F 8.1-17x, G 2.1-6.5x.
- order: each list goes on where the one before ended: **E** (`rocksdb-004`). Gain over A 13-31x, B 9.6-20x, C 3.0-4.7x, D 3.0-4.8x, F 23-33x, G 1.47-2.4x, H 1.98-3.1x.
- hits: only about 50 different values; size: about 60 values: **G** (`rocksdb-004` + `croaring-063`). Gain over A 2.6-2.7x, B 3.4-3.6x, C 1.35-1.38x, D 1.97-2.0x, E 1.43-1.45x, F 4.0-4.2x, H 4271-4397x.
- Anything else: **E** (`rocksdb-004`), the best over all measured cases without special needs. Gain over A 0.90-31x.

## Notes

- See the path `different-values-of-one-list` if all values stand in one list.
- See the path `ids-of-unknown-number` if the numbers are ids below a known bound and the lists are sorted.
- See the path `ids-of-a-few-lists-without-repeats` if there are only a few short lists and the order of arrival must stay.
- The vectors of G compare 4 values with SSE2, which every 64-bit x86 processor has.
- H needs room for the largest value: set a limit before it is chosen.
- E must not have a branch at "equal to the one before": with repeats at random places it is often guessed wrong.
