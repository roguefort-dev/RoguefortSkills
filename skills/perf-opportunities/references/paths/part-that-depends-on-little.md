# Part that depends on little

Problem: A value is made of a slow part, which depends on a few inputs that change rarely, and a fast part, which depends on all; work it out for one state after the other.

Search words: cache key, state hash, partial key

## Versions

- **A**: both parts are worked out each time
- **B** `kafka-071`: the slow part of the last state is kept and used again while its inputs are the same
- **C** `postgresql-109`: a table of 8,192 entries with one place for each hash; a new value overwrites the old one
- **D** `jemalloc-006`: a table of 64 entries, and 8 more for those that were pushed out
- **E** `postgresql-109`: a hash map of the library, emptied when it holds 8,192 values

## Go straight to

- hits: the few inputs take a few hundred different values: **C** (`postgresql-109`). Gain over A 34-42x, B 1.63-7.4x, D 1.32-4.4x, E 1.23-1.54x.
- hits: the few inputs take thousands of different values and return to them: **E** (`postgresql-109`). Gain over A 7.1-24x, B 1.50-21x, C 1.23-4.7x, D 1.50-20x.
- hits: the few inputs are new each time: **A**. Gain over B 1.00x, C 1.00x, D 1.01x, E 1.02-1.03x.
- Anything else: **E** (`postgresql-109`), the best over all measured cases without special needs. Gain over A 0.98-28x.

## Notes

- See the path `costly-value-before-a-long-rest` if the slow part is followed by work that is often cut short.
- The key must hold every input of the slow part. If something else changes, all entries must go.
- If the inputs change in a few percent of the steps only, keeping the last value already brings most of the gain, without a table.
- Measured with a slow part of about 400 ns and a fast one of about 20 ns. If the slow part costs hardly more than a look into a table, working it out each time can be as good.
- C, D and E keep their table all the time; several threads need one each, or a lock.
