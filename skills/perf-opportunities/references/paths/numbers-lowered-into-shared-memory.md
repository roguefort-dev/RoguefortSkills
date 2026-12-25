# Numbers lowered into shared memory

Problem: Copy a list of 32-bit numbers into a block of bytes when the compiler must assume that the two places can overlap, as with memory that is shared with others.

Search words: aliasing, bounds check, memcpy, volatile

## Versions

- **A**: a range check for each number, in the loop itself
- **B** `mesen2-062`: one check for the whole list, then one copy of all bytes that allows an overlap. Not if the bytes of a number have another order there than in the processor.
- **C** `h2o-070`: one check for the whole list, then a loop that converts and stores each number
- **D** `h2o-070`: one check for the whole list, then a loop that moves two vector registers of 16 bytes in each round. Not if the bytes of a number have another order there than in the processor.

## Go straight to

- size: up to about 20 numbers: **D** (`h2o-070`). Gain over A 1.31-2.4x, B 0.97-1.46x, C 1.06-1.53x.
  - If the bytes of a number have another order there than in the processor: **C** (`h2o-070`). Gain over A 1.10-1.64x.
- size: about 200 to 5,000 numbers: **C** (`h2o-070`). Gain over A 1.14-1.60x, B 0.98-1.00x, D 1.09-1.32x.
- size: about 500,000 numbers: **A**. Gain over B 1.70-1.85x, C 1.70-1.85x, D 1.04-1.15x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `numbers-lowered-into-foreign-memory` if the two places are known to lie apart.
- If the places really overlap, only B copies the old values of the whole list.
- If the list does not fit, A has already written its beginning.
- B and C become the same call of the copy function of the C library here. For 2 MB it took as long as stores that go past the cache, so A and D were faster while both places were in the cache.
