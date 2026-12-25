# Objects behind some but not others

Problem: List the objects that a receiver lacks: everything that can be reached from one version but not from another one.

Search words: reachability, set difference, commit graph, git

## Versions

- **A**: the set of everything behind the wanted version and the set of everything behind the known version are collected, and one is taken from the other
- **B** `esbuild-003`: one array of marks: first everything behind the known version is marked, then the walk from the wanted version stops at every mark
- **C** `git-103` + `dolphin-173`: for every 100th version a set of bits of all objects behind it is stored; a walk that meets such a version adds its bits, and the difference is taken word by word. Takes more memory.
- **D** `git-103` + `dolphin-173` + `croaring-001`: the same, but parts of the stored bits that are empty are left out. Takes more memory.
- **E** `git-051`: the versions between the two are found first; then only the folders of the versions at the border are marked as known. Not if no number or date tells that a version is newer than all versions behind it.

## Go straight to

- hits: the receiver has an older version: **E** (`git-051`). Gain over A 59-1434x, B 8.0-180x, C 0.98-12x, D 0.93-12x.
  - If no number or date tells that a version is newer than all versions behind it: **C** (`git-103` + `dolphin-173`). Gain over A 56-127x, B 7.5-16x, D 0.94-0.99x.
    - If memory is tight: **B** (`esbuild-003`). Gain over A 7.4-8.0x.
- hits: the receiver has nothing: **C** (`git-103` + `dolphin-173`). Gain over A 58x, B 20-21x, D 0.99-1.01x, E 21-22x.
  - If memory is tight: **B** (`esbuild-003`). Gain over A 2.8-2.9x, E 1.02-1.07x.
- Anything else: **B** (`esbuild-003`), the best over all measured cases without special needs. Gain over A 2.8-8.0x.

## Notes

- See the path `objects-of-one-kind-in-a-set` if only the objects of one kind are wanted out of such a set.
- See the path `rejected-versions-of-a-package` if the set holds the rejected versions of one package.
- See the path `versions-ahead-and-behind` if versions are counted for many branches against one main line.
- See the path `bitmaps-of-chosen-versions` for how the stored bitmaps are made.
- See the path `versions-behind-one-start` if it is only asked which of some marked versions lie behind the branch.
- E can send an object again that the receiver has only from a version before the border. That must do no harm.
- The stored bits must be made for new versions. That is not part of the times.
- Not exactly the same result: within objects that the receiver has already: only the last version may list some of them again.
