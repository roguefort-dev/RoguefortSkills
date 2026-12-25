# Use counts in little memory

Problem: How often was each key asked for lately, answered roughly from little memory; four counters for each key, the smallest counts, and all are halved from time to time.

Search words: count-min sketch, tinylfu, aging, decay, doorkeeper

## Versions

- **A**: four rows of 32-bit counters
- **B** `caffeine-039`: four rows of 4-bit counters, 16 in a word, halved together with a shift and a mask
- **C** `caffeine-039`: 4-bit counters, all four of a key in one cache line, the line and the places in it from the same bits of the hash. Not if a key that was never seen must seldom look used.
- **D** `caffeine-039` + `rocksdb-038` + `folly-061`: as C, the line from the high bits of the hash, the places from a product
- **E** `caffeine-039` + `rocksdb-038` + `folly-061`: as C, the line from the low bits, the places from bits of a product above them
- **F** `caffeine-039` + `rocksdb-038` + `caffeine-029`: as D with half as many counters; the first sighting of a key only sets bits in a bitmap
- **G** `caffeine-039` + `rocksdb-038` + `caffeine-022`: as D, one word is halved after every few additions instead of all at once
- **H** `caffeine-039` + `rocksdb-038` + `scylladb-027`: as D, each line remembers the last halving it has seen and catches up when it is touched
- **I** `dragonfly-015`: two cells for each key with a part of the key and a count, which other keys lower by chance. Not if old counts must be halved at a fixed time.

## Go straight to

- size: any; use: speed: **E** (`caffeine-039` + `rocksdb-038` + `folly-061`). Gain over A 1.34-1.48x, B 1.40-1.64x, C 0.99-1.07x, D 0.98-1.06x, F 1.36-1.61x, G 1.00-1.12x, H 1.10-1.24x, I 1.02-1.74x.
- size: any; use: the order of two keys by use must be right (lowest share): **F** (`caffeine-039` + `rocksdb-038` + `caffeine-029`). Gain over A 66-69x, B 0.77-1.59x, C 2.3-9.9x, D 0.79-1.74x, E 0.82-1.60x, G 3.9-6.3x, H 0.79-1.74x, I 14-17x. Slower than B in "4096 entries: pairs in the wrong order" (compiled for plain x86-64), D in "4096 entries: pairs in the wrong order" (compiled for plain x86-64), E in "4096 entries: pairs in the wrong order" (compiled for plain x86-64), H in "4096 entries: pairs in the wrong order" (compiled for plain x86-64).

## Notes

- See the path `counters-that-decay` if each key has a counter of its own.
- A never seen key looks used in nearly all cases with A, because its few wide counters are all taken; F and I have the fewest such errors.
- A to F stop at each halving until all words are done. With G and I no addition takes long; H still visits a small part of the lines at each halving, so that no line misses many of them.
- Not exactly the same result: within the errors of the estimates, which differ; all versions but F have the same memory.
