# Versions inside rejected ranges

Problem: Mark those of the sorted versions of a package that lie in a sorted list of separate ranges.

Search words: semver, two pointers, package manager

## Versions

- **A**: for each version a binary search in the ranges
- **B** `redis-018`: one walk through both lists, version by version
- **C** `netty-008`: the range of the version before and the one after it are tried first, then a binary search
- **D** `croaring-003`: from the range of the version before in steps that double, then a binary search between the last two
- **E** `pebble-008`: for each range its first and last version by binary search
- **F** `kafka-011`: one walk range by range; a whole run of versions is marked at once

## Go straight to

- size: at most 1 range for 15 versions: **F** (`kafka-011`). Gain over A 1.97-7.3x, B 1.15-3.0x, C 1.26-3.7x, D 1.18-3.0x, E 1.19-2.2x.
- size: many more ranges than versions, such as 200 for 5: **A**. Gain over B 0.88-1.04x, C 0.83-1.04x, D 0.92-1.15x, E 15-19x, F 1.96-3.0x. Slower than B in "5 versions, 200 ranges, spread" (compiled with AVX-512), C in "5 versions, 200 ranges, spread" (compiled for plain x86-64).
- size: more than 1 range for 15 versions, up to about as many ranges as versions: **B** (`redis-018`). Gain over A 1.22-6.4x, C 1.07-2.2x, D 1.07-1.25x, E 1.37-9.6x, F 0.93-1.13x.
- Anything else: **F** (`kafka-011`), the best over all measured cases without special needs. Gain over A 0.33-7.3x. Slower than A in "5 versions, 200 ranges, none inside" (compiled with AVX-512).

## Notes

- See the path `any-version-inside-rejected-ranges` if only yes or no is wanted.
- See the path `rejected-versions-of-a-package` if a search rejects one version after another and asks for the newest that is left.
- See the path `ranges-of-one-set-without-another` if both lists are ranges.
- See the path `take-excluded-ids-out` if both lists hold single numbers.
- See the path `newest-version-inside-a-range` if only the newest usable version is wanted.
- Ranges that touch or overlap must be merged first, and both lists must be sorted by the same comparison.
