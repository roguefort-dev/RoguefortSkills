# Least used entry of a table

Problem: A cache counts the uses of each entry; when it is full, the entry used least often leaves.

Search words: lfu, frequency, eviction, linked list

## Versions

- **A**: all entries are looked at to find the one to leave
- **B** `varnish-005`: a heap by count, in which each entry knows its place
- **C** `haproxy-018`: an ordered tree by count
- **D** `caffeine-005`: a list of entries for each count, the lists linked in order of the count
- **E** `redis-004`: the least used of five entries taken at random. Not exact.

## Go straight to

- hits: nearly every request; size: up to about 5,000 entries: **A**. Gain over B 7.4-9.3x, C 74-119x, D 6.2-15x, E 1.03-1.17x.
- hits: nearly every request; size: hundreds of thousands of entries: **E** (`redis-004`). Gain over B 7.2-8.3x, C 110-112x, D 5.7-5.8x.
  - If the result must be exact: **D** (`caffeine-005`). Gain over B 1.26-1.45x, C 19-20x.
- hits: many requests hit, others miss (skewed keys): **E** (`redis-004`). Gain over A 2.9-148x, B 1.08-2.7x, C 3.6-11x, D 0.99-1.69x.
  - If the result must be exact: **D** (`caffeine-005`). Gain over A 3.0-110x, B 1.02-1.63x, C 3.6-6.7x.
- hits: nearly every request misses: **D** (`caffeine-005`). Gain over A 7.0-537x, B 2.0-3.7x, C 4.8-9.1x, E 0.92-2.6x.
- Anything else: **D** (`caffeine-005`), the best over all measured cases without special needs. Gain over A 0.07-537x. Slower than A in "100 entries, nearly all hits" (compiled for plain x86-64).

## Notes

- See the path `cache-eviction-policy` if the rule for the entry to leave can still be chosen.
- See the path `entries-with-different-costs` if entries also differ in what it costs to make them again.
- See the path `pools-in-order-of-their-free-blocks` if pools are ordered by their number of free blocks, and this number also falls.
- Counts that never fall keep old favourites for ever: halve them now and then.
- Not exactly the same result: within the choice: E lets another rarely used entry leave, all others take the least used one, the oldest among equals.
