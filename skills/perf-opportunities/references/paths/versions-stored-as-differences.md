# Versions stored as differences

Problem: Store hundreds of versions of a file, most of them as differences to another version, and rebuild any of them.

Search words: delta chain, packfile, git, compression, depth

## Versions

- **A**: every version is stored whole. Takes more memory.
- **B**: each version is a difference to the one before it, without a limit
- **C** `git-001`: the same with a full copy after 250 steps
- **D** `git-001`: a full copy after 50 steps. Takes more memory.
- **E** `git-001`: a full copy after 10 steps. Takes more memory.
- **F** `git-001`: the smallest difference to one of the ten versions before; at most 50 steps. Takes more memory.
- **G** `git-001` + `git-002`: the same, but a base with many steps must save more to be chosen; at most 50 steps
- **H** `git-001`: the smallest of ten; at most 10 steps. Takes more memory.
- **I** `git-001` + `git-002`: a deep base must save more; at most 10 steps. Takes more memory.
- **J** `git-001` + `git-002`: the newest version is whole, the older ones are differences to one of the ten versions after them; a deep base must save more; at most 50 steps. Takes more memory.
- **K** `git-001` + `mesen2-103`: every tenth version is whole; the others are differences to the last whole one. Takes more memory.
- **L** `git-001` + `mesen2-103`: every fiftieth version is whole; the others are differences to it. Takes more memory.

## Go straight to

- use: versions are rebuilt: **K** (`git-001` + `mesen2-103`). Gain over B 93-226x, C 36-45x, D 11-13x, E 2.1-2.4x, F 8.3-9.0x, G 9.7-12x, H 3.0-3.4x, I 3.3-3.6x, J 5.5-8.6x, L 1.77-2.1x.
  - If memory is tight: **G** (`git-001` + `git-002`). Gain over B 8.8-23x, C 2.9-4.0x.
- use: the store should be small, versions are seldom rebuilt (fewest MB): **B**. Gain over A 59x, C 1.20x, D 2.1x, E 6.2x, F 1.76x, G 1.48x, H 4.1x, I 2.6x, J 1.72x, K 8.7x, L 11x.

## Notes

- No compressor worked behind the differences. In a real store all sizes are smaller.
- With the newest version whole, a new version means that the one before it must be stored anew.
- To read a version that is stored whole is one copy. That was not timed.
