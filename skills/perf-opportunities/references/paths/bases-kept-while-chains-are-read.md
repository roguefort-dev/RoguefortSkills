# Bases kept while chains are read

Problem: Versions of files are stored as differences to a base, which can itself be a difference; bases that were built are kept for later reads.

Search words: delta chain, lru, eviction, git

## Versions

- **A**: 256 slots, picked by a hash of the number; a new base throws the old one out
- **B** `jemalloc-006`: the same slots and a short list of the last 16 bases thrown out
- **C**: one list by last use with a limit in bytes; texts leave before folders
- **D** `mesen2-104`: one list by last use with a limit in bytes
- **E** `mesen2-104` + `memcached-056`: two lists: a base moves to the second one when it is used again
- **F** `duckstation-202`: each base has the time of its last use; when full, all are sorted and the oldest quarter is dropped
- **G**: nothing is kept

## Go straight to

- size: a cache of about 1 MB, or 4 MB for the versions of a history read from the newest on: **A**. Gain over B 0.98-1.01x, C 2.6-4.1x, D 1.41-2.5x, E 1.08-2.2x, F 1.60-2.8x, G 1.23-2.5x.
- size: a cache of about 16 MB, or 4 MB for versions read at random: **E** (`mesen2-104` + `memcached-056`). Gain over A 1.44-2.4x, B 1.40-2.4x, C 1.13-4.9x, D 0.98-1.83x, F 1.03-2.1x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `every-version-once-from-its-bases` if all versions are read once, in an order you can choose.
- The slots of A and B limit the number of bases and not their bytes: large files can take much memory. They were not held to the limit that the cases name: if it is strict, take the best of the others.
