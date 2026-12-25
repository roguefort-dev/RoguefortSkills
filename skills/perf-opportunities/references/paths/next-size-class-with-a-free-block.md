# Next size class with a free block

Problem: Take a free block from the lists of an allocator: from the list of the wanted size class or, if it is empty, from the next larger class that has one.

Search words: tlsf, segregated fit, bit scan

## Versions

- **A**: the lists are looked at one after the other until one is not empty
- **B**: each class notes the next class that is not empty; the notes are corrected when a list becomes empty or gets its first block
- **C** `jemalloc-001`: one bit for each class that is not empty; the next set bit gives the class
- **D** `folly-003`: the lowest and the highest class with a free block are kept, and the walk stays between them

## Go straight to

- hits: nearly every list has a free block: **A**. Gain over B 1.19-1.23x, C 1.31-1.44x, D 1.43-1.55x.
- hits: most lists are empty: **C** (`jemalloc-001`). Gain over A 1.41-2.7x, B 2.0-6.1x, D 1.33-2.1x.
- Anything else: **C** (`jemalloc-001`), the best over all measured cases without special needs. Gain over A 0.69-2.7x. Slower than A in "512 classes, many blocks" (compiled with AVX-512).

## Notes

- With more than 64 classes C reads word after word until one is not zero. A second level of bits, one for each word, avoids that.
