# Versions that changed a path

Problem: Find the versions of a folder tree in which a given path changed.

Search words: git log, bloom filter, commit graph, tree diff, blame

## Versions

- **A**: the path is looked up from the top folder in every version and in the one before; the two hashes are compared
- **B** `polars-046`: both walks go down together and stop at the first folder whose hash is equal
- **C** `polars-046` + `pebble-013`: the same, and the folders of the older version are kept for the next step
- **D** `rocksdb-036`: a filter for each version with the changed files and the folders above them; only at "maybe" the folders are read
- **E** `rocksdb-036` + `git-036`: the filter is also asked for the folders above the path; a single "no" is enough
- **F** `mgba-197`: a filter of a single word of 64 bits for each version
- **G** `rocksdb-036` + `tigerbeetle-067`: all bits of a path lie in one block of 256 bits, and the block is tested at once
- **H** `rocksdb-036` + `tigerbeetle-067` + `git-036`: the same, and the folders above are asked too
- **I** `meshopt-078`: a table leads from each path, folders too, to the list of the versions that changed it. Not if no list for every path can be made and kept up to date.

## Go straight to

- use: any path, also a folder or one that does not exist: **I** (`meshopt-078`). Gain over A 7107-229434x, B 5856-178132x, C 4756-137302x, D 681-4668x, E 569-2325x, F 1554-33528x, G 546-973x, H 454-777x.
  - If no list for every path can be made and kept up to date: **H** (`rocksdb-036` + `tigerbeetle-067` + `git-036`). Gain over A 13-362x, B 11-296x, C 8.9-234x, D 1.28-8.3x, E 1.08-4.2x, F 2.9-60x, G 1.04-1.55x.
- use: room for the index (fewest MB): **F** (`mgba-197`). Gain over D 2.4x, I 9.5x.

## Notes

- See the path `last-change-of-every-file` if the last change of all files of a folder is wanted at once.
- Asking for the folders above needs a filter that holds them. A version with very many changes has no filter and is always looked at.
- The hashes must be so wide that two different folders never have the same one.
- The blocks took about twice the room of the filters.
