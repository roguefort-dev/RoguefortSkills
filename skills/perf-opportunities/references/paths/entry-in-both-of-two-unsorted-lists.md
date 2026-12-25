# Entry in both of two unsorted lists

Problem: Tell whether two unsorted lists of names have an entry in common.

Search words: intersection, nested loop

## Versions

- **A**: each name of one list is compared with each name of the other
- **B**: references to the shorter list are sorted; each name of the longer list is looked up in them
- **C**: references to the longer list are sorted; each name of the shorter list is looked up in them
- **D** `kafka-011`: both lists are sorted, then one walk goes through both
- **E** `duckdb-030`: a hash set of the shorter list, asked for each name of the longer one
- **F**: comparison of all pairs if there are few, else the shorter list is sorted
- **G** `duckdb-030`: comparison of all pairs up to 10,000 of them, else a hash set of the shorter list

## Go straight to

- size: up to 30,000 pairs of names (one length times the other): **A**. Gain over B 1.27-7.2x, C 1.26-31x, D 1.83-43x, E 1.01-18x, F 1.03-7.4x, G 0.97-1.64x.
- size: 90,000 pairs of names or more: **G** (`duckdb-030`). Gain over A 1.19-4.7x, B 1.35-1.92x, C 1.53-2.2x, D 2.3-2.9x, E 0.99-1.06x, F 1.49-1.94x.
- Anything else: **G** (`duckdb-030`), the best over all measured cases without special needs. Gain over A 0.61-4.7x. Slower than A in "30 and 1000 names" (compiled for plain x86-64).
