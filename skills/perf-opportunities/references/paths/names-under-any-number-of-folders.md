# Names under any number of folders

Problem: Find the entries of a folder tree that fit a pattern such as **/lib/**/*.js.

Search words: glob, wildcard, directory walk, pruning, backtracking

## Versions

- **A**: at every "**" the walk starts a second walk: one for "no further folder", one for "one folder more"
- **B** `re2-010`: the same walks, but each pair of folder and pattern position is marked and taken once
- **C** `bun-001`: one walk; each folder carries the set of active pattern positions as bits
- **D** `bun-001`: one walk; each folder carries a list of active positions
- **E** `memchr-009`: one walk; all parts of the pattern are compared with the name, then one shift moves all positions
- **F** `re2-033`: one walk; a table from (set of positions, name) to the next set, filled when first asked. Not if the names of the entries have no numbers of their own.
- **G**: all folders are read and each full path is matched against the whole pattern

## Go straight to

- shape: no "**" in the pattern: **A**. Gain over B 1.18-1.51x, C 1.03-1.07x, D 1.36-1.85x, E 1.10-1.26x, F 1.51-2.3x, G 289-704x.
- shape: one "**" in the pattern: **F** (`re2-033`). Gain over A 1.51-1.66x, B 1.60-1.74x, C 1.59-1.72x, D 7.9-8.1x, E 1.72-1.86x, G 5.5-8.3x.
  - If the names of the entries have no numbers of their own: **A**. Gain over B 1.04-1.06x, C 0.97-1.14x, D 4.8-5.3x, E 1.10-1.14x, G 3.7-5.1x.
- shape: two or more "**" in the pattern: **F** (`re2-033`). Gain over A 2.0-3.7x, B 1.69-2.7x, C 1.40-1.94x, D 6.8-7.7x, E 2.1-3.2x, G 5.9-7.6x.
  - If the names of the entries have no numbers of their own: **C** (`bun-001`). Gain over A 1.39-1.92x, B 1.16-1.54x, D 3.5-5.2x, E 1.08-1.97x, G 3.5-4.3x.
- shape: a folder name behind a "**"; use: reading a folder from the disk is slow (fewest reads): **C** (`bun-001`). Gain over A 1.40-3.5x, B 1.40-2.2x, E 1.00x, F 1.00x, G 1.00x.
- Anything else: **C** (`bun-001`), the best over all measured cases without special needs. Gain over A 0.88-1.92x. Slower than A in "one ** at the start, ns per entry" (compiled for plain x86-64).

## Notes

- See the path `folders-walked-for-a-pattern` if no pattern holds "**": each "*" stands for one name, and there may be several patterns.
- The times are for a tree in memory. On a disk each folder read costs system calls, so the number of folders read decides.
- Join neighbouring "**" to one before the walk, and treat a "**" at the end apart: the versions do not agree on them. C, E and F keep the positions in one 64-bit word, so a pattern can have at most 63 parts.
- A can reach the same entry twice if the pattern has two or more "**": collect the results in a set.
