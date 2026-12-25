# Every version once from its bases

Problem: Build every version of a store once, each from its base, beginning with those that are stored whole.

Search words: delta chain, topological sort, lru, base cache

## Versions

- **A**: no base is kept: every version is built from the start of its chain
- **B** `mesen2-104`: bases on which others depend are kept, up to 256 KB; the oldest leaves first
- **C** `mesen2-104`: the same, up to 4 MB. Takes more memory.

## Go straight to

- size: any: **C** (`mesen2-104`). Gain over A 12-13x, B 1.43-1.52x.
  - If memory is tight: **B** (`mesen2-104`). Gain over A 8.4-8.5x.

## Notes

- See the path `bases-kept-while-chains-are-read` if single versions are asked for.
- A base that is not kept costs its whole chain again, not only itself.
