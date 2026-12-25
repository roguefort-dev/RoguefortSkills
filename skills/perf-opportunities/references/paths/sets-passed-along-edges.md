# Sets passed along edges

Problem: Pass sets of small whole numbers along the edges of a graph; each node joins the sets of the nodes before it and adds its own.

Search words: dataflow, worklist, small set, union

## Versions

- **A**: an ordered set (a balanced tree)
- **B**: a hash set
- **C** `duckdb-101`: one bit for each possible number, joined with OR. Not if nodes times possible numbers would take too much memory.
- **D** `rocksdb-004`: all members are appended to a list, which is sorted once and freed of duplicates
- **E** `lucene-101`: a list as in D; a set that holds more than 1/64 of the possible numbers becomes bits

## Go straight to

- size: 256 to 4,096 possible numbers: **C** (`duckdb-101`). Gain over A 1.46-54x, B 2.1-31x, D 1.52-30x, E 1.11-2.3x.
  - If nodes times possible numbers would take too much memory: **E** (`lucene-101`). Gain over A 0.93-44x, B 1.32-26x, D 0.95-25x.
- size: 100,000 possible numbers, sets of about 5: **A**. Gain over B 1.38-1.41x, C 11-13x, D 1.01-1.03x, E 1.05x.
- size: 100,000 possible numbers, sets of about 300: **C** (`duckdb-101`). Gain over A 6.4-7.9x, B 3.0-3.4x, D 3.6-4.4x, E 1.36-1.57x.
  - If nodes times possible numbers would take too much memory: **E** (`lucene-101`). Gain over A 4.7-5.0x, B 2.2x, D 2.7-2.8x.
- use: memory counts; size: sets of about 5 (fewest bytes per set): **D** (`rocksdb-004`). Gain over A 1.37x, B 2.3x, C 0.99-387x, E 1.25-1.45x.
- use: memory counts; size: 256 possible numbers, sets of about 100 (fewest bytes per set): **C** (`duckdb-101`). Gain over A 16x, B 40x, D 13x, E 1.74x.
  - If nodes times possible numbers would take too much memory: **E** (`lucene-101`). Gain over A 9.3x, B 23x, D 7.4x.
- use: memory counts; size: 4,096 to 100,000 possible numbers, sets of about 100 to 300 (fewest bytes per set): **D** (`rocksdb-004`). Gain over A 1.25-1.26x, B 2.9-3.1x, C 1.28-12x, E 1.22-5.7x.
- Anything else: **E** (`lucene-101`), the best over all measured cases without special needs. Gain over A 0.93-44x.

## Notes

- See the path `facts-spread-over-a-flow-graph` if the order in which the nodes are visited is open.
- The bits need nodes times possible numbers. Set a limit before the numbers grow with the input.
- The bits lie in memory that is kept from call to call and cleared; fresh memory from the system costs more.
- The bytes of A and B are estimates, not counted. B used a cheap hash.
- Not exactly the same result: within the order of the members: B has none, the others hold them in rising order.
