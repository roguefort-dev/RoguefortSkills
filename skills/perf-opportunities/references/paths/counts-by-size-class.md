# Counts by size class

Problem: Put the size of each packet into one of 8 classes whose limits mostly double, and count the classes.

Search words: histogram, log2, clz, statistics

## Versions

- **A**: one comparison after the other, from the smallest class up
- **B** `mimalloc-031`: the place of the highest bit gives the class; the classes at both ends, which do not fit the rule, are found with branches
- **C** `mimalloc-031`: the same, but the ends are corrections of the class that are added without a branch
- **D** `redis-111`: a table with one byte for each size up to the last limit; larger sizes are cut to it
- **E**: the results of the seven comparisons are added up, 32 sizes in a loop that the compiler can vectorize

## Go straight to

- order: nearly always the same size: **D** (`redis-111`). Gain over A 1.18-1.26x, B 1.11-1.19x, C 2.1-2.2x, E 3.7-4.3x.
- order: a few sizes in random order: **D** (`redis-111`). Gain over A 3.8-4.1x, B 2.9-3.3x, C 1.01-1.07x, E 0.97-1.09x.
- order: any size: **D** (`redis-111`). Gain over A 7.3-7.7x, B 4.0-4.1x, C 1.42-1.48x, E 1.10-1.27x.
- Anything else: **D** (`redis-111`), the best over all measured cases without special needs. Gain over A 1.18-7.7x.

## Notes

- See the path `histogram-slot-of-a-value` if each doubling has several slots, or the values have no small upper limit.
- The table of D takes about 1.5 KB of the first cache. If the program needs that room for other data, C comes closest.
- E needs many sizes at once; the others also work for one size at a time.
