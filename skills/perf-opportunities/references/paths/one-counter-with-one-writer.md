# One counter with one writer

Problem: Count events in one counter, or in a few hundred, that only one thread ever writes, while others may read them.

Search words: plain store, relaxed, metrics

## Versions

- **A**: an atomic addition for each event
- **B**: a plain load, add and store
- **C** `redis-082`: exact up to a few thousand; then a larger step is added with a falling chance, by a load and a store. Not exact.
- **D** `redis-082`: eight bits for each counter, which go up with a falling chance. Not exact.

## Go straight to

- rate: one event right after the other: **B**. Gain over A 6.7x, C 5.1-7.2x, D 5.3-6.2x.
- rate: tens of nanoseconds of other work between two events: **A**. Gain over B 1.00x, C 1.00-1.02x, D 1.00x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-6.7x.

## Notes

- See the path `one-counter-for-many-threads` if several threads raise the same counter.
- See the path `count-kept-by-one-thread` if there is one counter, and one event follows right after the other.
- If other threads read the counter, B needs a load and a store that cannot be torn (atomic, but without a lock).
- C and D only save memory: large counts fit into few bits.
- Not exactly the same result: within the error of the counts: A and B are exact, C is off by up to about 1% and D by 10 to 20%.
