# Newest version inside a range

Problem: Find the newest usable version of a package inside a range of versions, in the sorted list of all its versions.

Search words: semver, package manager, resolver

## Versions

- **A**: the list is walked from the newest version down, and the versions are lists of numbers
- **B**: the same walk, but it stops at the first version below the range
- **C** `kafka-015` + `rocksdb-001`: a binary search for the upper end of the range, then down from there; the versions are lists of numbers
- **D** `melonds-028`: each version is packed into one 64-bit number; walk from the newest down. Not if a version can have more than four parts, or a part above 65,535.
- **E** `melonds-028` + `kafka-015` + `rocksdb-001`: packed versions, and a binary search for the upper end of the range. Not if a version can have more than four parts, or a part above 65,535.
- **F** `melonds-028` + `redis-046`: the places of the usable versions are kept in a list of their own, with packed versions; a binary search there. Not if a version can have more than four parts, or a part above 65,535. Not if every question can have another date limit.
- **G** `melonds-028` + `kafka-078`: packed versions; the last 16 are compared first, then a binary search. Not if a version can have more than four parts, or a part above 65,535.
- **H** `melonds-028` + `rocksdb-014`: packed versions; the place is guessed from the number, with halving if the guess is bad. Not if a version can have more than four parts, or a part above 65,535.
- **I** `melonds-028` + `tigerbeetle-011`: packed versions in the order of a search tree laid out level by level. Not if a version can have more than four parts, or a part above 65,535.

## Go straight to

- shape: a range with an upper end; use: every version is usable: **G** (`melonds-028` + `kafka-078`). Gain over A 3.8-5.7x, B 3.8-5.3x, C 4.9-6.5x, D 1.20-1.58x, E 0.96-1.13x, F 0.97-1.13x, H 1.87-2.3x, I 1.54-1.95x.
  - If a version can have more than four parts, or a part above 65,535: **A**. Gain over B 0.93-1.00x, C 0.85-1.70x. Slower than C in "one version" (compiled for plain x86-64).
- shape: a range without an upper end; use: every version is usable: **D** (`melonds-028`). Gain over A 5.2-5.4x, B 5.1x, C 17-18x, E 4.5-4.7x, F 4.5-4.7x, G 3.5-3.6x, H 2.8-2.9x, I 6.7-7.0x.
  - If a version can have more than four parts, or a part above 65,535: **A**. Gain over B 0.96-0.98x, C 3.3x.
- use: versions after a date limit do not count: **F** (`melonds-028` + `redis-046`). Gain over A 4.7-6.2x, B 3.7-5.1x, C 4.6-6.7x, D 1.42-1.76x, E 1.16-2.2x, G 1.19-1.98x, H 1.57-2.3x, I 1.60-2.4x.
  - If a version can have more than four parts, or a part above 65,535: **B**. Gain over A 1.21-1.29x, C 0.89-1.80x. Slower than C in "one version, date limit" (compiled with AVX-512).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-1.29x.

## Notes

- See the path `rejected-versions-of-a-package` if the search rejects version after version and must remember them.
- See the path `versions-inside-rejected-ranges` if every version is to be marked, not only the newest one found.
- The list that F keeps is made once for each date limit.
