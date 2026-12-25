# Rejected versions of a package

Problem: A search for package versions rejects one version after another; keep the rejected ones and find the newest that is left.

Search words: semver, package manager, resolver

## Versions

- **A**: each rejection is a tiny range of its own in a sorted list of ranges; the search for the newest version steps over one version at a time
- **B**: the same, but the search steps over all versions inside a range at once, with a binary search
- **C** `dolphin-303`: a rejection covers the whole gap between the neighbours of the version, so that rejections in a row join into one range. Not if versions can be added to the list of known versions while the set is in use.
- **D** `dolphin-303`: the same, and the search steps over a whole range at once. Not if versions can be added to the list of known versions while the set is in use.
- **E** `dolphin-303`: sorted runs of positions in the list of known versions. Not if versions can be added to the list of known versions while the set is in use.
- **F** `croaring-001` + `dolphin-173`: one bit for each known version; whole words of rejected versions are skipped. Not if versions can be added to the list of known versions while the set is in use.

## Go straight to

- order: rejected from the newest down: **E** (`dolphin-303`). Gain over A 13-117x, B 78-2531x, C 6.6-66x, D 8.5-16x, F 0.77-1.15x. Slower than F in "60 versions, from the newest down" (compiled with AVX-512).
  - If versions can be added to the list of known versions while the set is in use: **A**. Gain over B 5.8-22x.
- order: rejected at random places, or two versions in three: **F** (`croaring-001` + `dolphin-173`). Gain over A 15-48x, B 18-69x, C 12-27x, D 12-27x, E 4.7-16x.
  - If versions can be added to the list of known versions while the set is in use: **A**. Gain over B 1.06-1.48x.
- use: number of ranges that are kept (fewest pieces): **C** (`dolphin-303`). Gain over A 2.6-348x, E 1.00x.
  - If versions can be added to the list of known versions while the set is in use: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `packages-chosen-with-going-back` for the search itself.
- See the path `objects-behind-some-but-not-others` if you list what can be reached from one version and not from another.
- See the path `versions-ahead-and-behind` if the versions are those of a history with branches.
- See the path `versions-inside-rejected-ranges` if the rejected versions are given as ranges.
- See the path `newest-version-inside-a-range` if no versions are rejected one by one; a single range is given.
- In C and D a version that is published later inside a gap counts as rejected, although nobody looked at it. In E and F it moves the positions.
- Measured with 60 and 800 known versions. F reads all its words for a question in the worst case, so its cost grows with the list.
- The time also holds one joining of the set with a second one at the end.
