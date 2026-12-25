# Items reached from roots

Problem: Mark all records that can be reached from some roots, and go through the references of each once.

Search words: visited set, reachability, garbage collector, dead code

## Versions

- **A**: the mark is in the record and is tested when a number leaves the work list; all marks are cleared before
- **B**: the mark is in the record, but it is tested and set before a number enters the work list. Not if the records must be visited in the order of the original.
- **C** `luajit-020`: the mark in the record is the number of the round, so nothing is cleared
- **D**: a byte for each record in a table of its own. Not if the records are known by address only and have no small numbers.
- **E** `sqlite-061`: a bit for each record in a table of its own. Not if the records are known by address only and have no small numbers.
- **F** `sqlite-061`: the bits, tested and set before a number enters the work list. Not if the records are known by address only and have no small numbers. Not if the records must be visited in the order of the original.
- **G** `meshopt-013`: the number of the round in a table of its own, so nothing is cleared. Not if the records are known by address only and have no small numbers.

## Go straight to

- shape: about 3 references for each record: **B**. Gain over A 1.20-1.29x, C 1.13-1.81x, D 1.05-2.0x, E 1.19-1.60x, F 0.93-1.02x, G 1.01-1.09x.
  - If the records must be visited in the order of the original: **G** (`meshopt-013`). Gain over A 1.13-1.23x, C 1.06-1.69x, D 0.98-1.91x, E 1.10-1.49x.
    - If the records are known by address only and have no small numbers: **A**. Gain over C 0.91-1.41x.
- shape: about 20 references for each record: **B**. Gain over A 1.31-1.52x, C 1.24-1.65x, D 1.24-1.46x, E 1.27-1.48x, F 1.13-1.27x, G 1.18-1.24x.
  - If the records must be visited in the order of the original: **G** (`meshopt-013`). Gain over A 1.10-1.25x, C 1.04-1.33x, D 1.05-1.18x, E 1.05-1.21x.
    - If the records are known by address only and have no small numbers: **A**. Gain over C 0.93-1.21x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `check-of-types-with-shared-parts` if one node after the other is tested together with all that it refers to.
- See the path `common-ancestors-in-a-history` if two marks spread through a history of versions.
- See the path `objects-marked-through-a-graph` if the objects lie anywhere in a large memory and must be opened to see their references.
- See the path `inputs-named-many-times` if a hash set of the nodes on the open path is kept against cycles.
- When the number of the round wraps around, C and G must clear all marks once.
- E and F need one bit for each record, D eight, the others 32 as written here.
