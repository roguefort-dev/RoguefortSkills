# Notes of each member

Problem: Go through the members of a large type and give each one the notes that belong to it, from one unordered list of notes.

Search words: counting sort, csr, group by, metadata

## Versions

- **A**: the whole list of notes is read for each member
- **B** `meshopt-078`: the notes are sorted by member; a binary search finds the first note of a member
- **C** `meshopt-078`: the notes are sorted by member, and one pointer moves along with the members. Not if the members are asked in any order, or one of them twice.
- **D**: the notes are put into an ordered tree by member
- **E** `meshopt-078` + `duckdb-021`: the notes are counted for each member and placed in one pass; a table holds the first place of each member. Not if the members have no small numbers without large gaps.
- **F**: a hash map with a list of notes for each member

## Go straight to

- size: about 20 members; use: all members are asked once in their order: **C** (`meshopt-078`). Gain over A 3.1-3.6x, B 1.42-1.60x, D 4.4-6.2x, E 1.01-1.20x, F 6.4-8.7x.
  - If the members are asked in any order, or one of them twice: **E** (`meshopt-078` + `duckdb-021`). Gain over A 3.0-3.1x, B 1.33-1.42x, D 4.2-5.2x, F 6.2-7.5x.
    - If the members have no small numbers without large gaps: **B** (`meshopt-078`). Gain over A 2.1-2.3x, D 3.0-3.9x, F 4.3-5.5x.
- size: about 20 members; use: a few members are asked, once: **A**. Gain over B 2.5-3.2x, D 8.4-9.0x, E 3.0x, F 24-26x.
- size: 2,000 members or more; use: the list of notes is new each time: **E** (`meshopt-078` + `duckdb-021`). Gain over A 101-577x, B 4.2-9.4x, C 2.5-3.4x, D 11-22x, F 6.4-36x.
  - If the members have no small numbers without large gaps: **B** (`meshopt-078`). Gain over A 17-84x, C 0.35-0.48x, D 1.87-3.9x, F 1.10-5.4x. Slower than C in "2000 members, notes mostly at a few, all in order" (compiled with AVX-512).
- use: the prepared notes stay, and all members are asked in their order: **C** (`meshopt-078`). Gain over B 2.7-12x, D 8.2-33x, E 0.98-1.12x, F 1.66-4.1x.
  - If the members are asked in any order, or one of them twice: **E** (`meshopt-078` + `duckdb-021`). Gain over B 2.4-12x, D 7.8-33x, F 1.57-3.6x.
    - If the members have no small numbers without large gaps: **F**. Gain over B 1.55-6.3x, D 3.0-15x.
- use: the prepared notes stay, and members are asked in any order: **E** (`meshopt-078` + `duckdb-021`). Gain over B 1.77-7.5x, D 4.1-22x, F 1.25-2.7x.
  - If the members have no small numbers without large gaps: **F**. Gain over B 1.35-4.3x, D 3.2-13x.
- Anything else: **B** (`meshopt-078`), the best over all measured cases without special needs. Gain over A 0.32-84x. Slower than A in "20 members, notes even, a tenth at random" (compiled for plain x86-64).

## Notes

- See the path `group-items-by-key` if only the time to build the lists of all keys counts.
- See the path `items-of-each-key-read-in-order` if the lists are ready and are only read.
- The notes of one member keep their order only if the sort is stable.
- The hash map was timed with a cheap hash. A hash that resists chosen keys is slower.
