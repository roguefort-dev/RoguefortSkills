# Equal blocks with frequent lines

Problem: Compare two texts: find the longest block of equal lines, then the same on both sides of it.

## Versions

- **A**: a hash map gives the list of all places of a line; all of them are visited for each line
- **B** `clickhouse-016`: lines that make up more than 1% of a long text are left out of the map and only make a found block longer. Not if the longest block must be found in every case.
- **C** `curl-015`: each different line gets a small number, and the places stand in one array found by that number
- **D** `clickhouse-016` + `curl-015`: both. Not if the longest block must be found in every case.

## Go straight to

- shape: 40% of the lines are frequent ones, such as empty lines: **D** (`clickhouse-016` + `curl-015`). Gain over A 1.96-9.5x, B 1.37-1.74x, C 1.54-8.1x.
  - If the longest block must be found in every case: **C** (`curl-015`). Gain over A 1.10-1.27x.
- shape: few or no frequent lines: **C** (`curl-015`). Gain over A 1.45-2.1x, B 1.51-2.0x, D 0.90-1.01x. Slower than D in "3,000 lines, 5% frequent (for each line)" (compiled for plain x86-64).
- Anything else: **C** (`curl-015`), the best over all measured cases without special needs.

## Notes

- Not exactly the same result: within the choice of blocks: B and D can miss the longest block if it is made of frequent lines.
