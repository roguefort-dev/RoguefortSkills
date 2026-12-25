# Mirror of a changing table

Problem: Keep a dense array with a converted copy of each living object, when some objects change, come or go in each round.

Search words: sparse set, dirty, swap-remove

## Versions

- **A**: the array is built anew from all living objects
- **B** `rocksdb-051` + `entt-056`: only changed entries are written; the last entry fills a hole; a hash map tells the place of an object
- **C** `rocksdb-051` + `entt-056` + `entt-049`: the same, and a plain array from object number to place instead of the map. Not if the object numbers are large or have wide gaps.
- **D** `rocksdb-051` + `entt-056` + `entt-049` + `bevy-033`: the same, but built anew if changed, new and removed objects together are more than seven eighths of all objects. Not if the object numbers are large or have wide gaps.

## Go straight to

- rate: up to about 5% of the objects change in a round: **C** (`rocksdb-051` + `entt-056` + `entt-049`). Gain over A 5.7-552x, B 1.59-2.5x, D 0.95-1.13x.
  - If the object numbers are large or have wide gaps: **B** (`rocksdb-051` + `entt-056`). Gain over A 2.4-270x.
- rate: about a third change: **C** (`rocksdb-051` + `entt-056` + `entt-049`). Gain over A 1.43-2.5x, B 1.59-2.4x, D 0.96-1.11x.
  - If the object numbers are large or have wide gaps: **A**. Gain over B 0.67-1.59x. Slower than B in "2000 objects, 30% change (ns)" (compiled for plain x86-64).
- rate: all change: **A**. Gain over B 2.1-3.7x, C 1.12-1.94x, D 0.98-1.07x.
- Anything else: **B** (`rocksdb-051` + `entt-056`), the best over all measured cases without special needs. Gain over A 0.27-270x. Slower than A in "200000 objects, all change (ns)" (compiled with AVX-512).

## Notes

- See the path `changed-entries-sent-to-a-device` if the array is copied to a device and the bytes on the way count.
- The program must report every change; a change that is not reported leaves an old entry in the copy.
- Measure the limit for building anew. Here patching with an array of places costs as much as building anew only when about nine tenths of the objects change, come or go; a limit of a quarter loses time.
- If the share of changes is not known before, take the version with the measured limit: it is close to the best at every share.
- Not exactly the same result: within the order of the entries: the patched array holds the same entries in other places.
