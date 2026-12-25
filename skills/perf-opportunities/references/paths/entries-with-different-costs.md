# Entries with different costs

Problem: A full cache drops the entry with the least worth: its cost to make plus a clock that rises with each eviction.

Search words: greedy dual, priority, sampling

## Versions

- **A**: all entries are looked at to find the least worth
- **B** `varnish-005`: a heap in which each entry knows its place
- **C** `caffeine-009`: costs rounded to their leading bits; a list for each class, and the heads of all lists are compared
- **D** `caffeine-009` + `varnish-005`: the same, with the heads in a small heap
- **E** `redis-004`: the least worth of five random entries. Not if the cost of making entries again counts.
- **F**: order of last use; the cost is ignored. Not if the cost of making entries again counts.

## Go straight to

- use: the cost of making entries again counts (lowest share): **C** (`caffeine-009`). Gain over E 1.01-1.82x, F 1.00-2.4x. A and B choose the least worth exactly and D chooses like C, so all four pay nearly the same; the cases below tell which of them is quick.
- use: the time of the cache itself counts; shape: many different costs: **E** (`redis-004`). Gain over A 5.6-105x, B 3.3-4.4x, C 4.3-6.8x, D 3.0-3.7x, F 1.32-1.82x.
  - If the cost of making entries again counts: **D** (`caffeine-009` + `varnish-005`). Gain over A 1.61-29x, B 0.95-1.38x, C 1.46-1.89x.
- use: the time of the cache itself counts; shape: a few different costs, or all equal: **E** (`redis-004`). Gain over A 3.3-85x, B 2.1-3.7x, C 1.42-3.4x, D 1.58-2.9x, F 1.34-1.70x.
  - If the cost of making entries again counts: **C** (`caffeine-009`). Gain over A 2.3-47x, B 1.07-1.87x, D 0.85-1.27x. Slower than D in "100000 entries, three costs" (compiled with AVX-512).
- Anything else: **D** (`caffeine-009` + `varnish-005`), the best over all measured cases without special needs. Gain over A 1.61-42x.

## Notes

- See the path `cache-eviction-policy` if all entries cost about the same to make.
- The times do not hold the cost of a miss.
- Not exactly the same result: within which entry leaves: C and D pay nearly the same as A and B, E and F clearly more for new entries.
