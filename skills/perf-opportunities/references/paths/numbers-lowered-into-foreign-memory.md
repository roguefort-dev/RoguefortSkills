# Numbers lowered into foreign memory

Problem: Copy a list of 32-bit numbers into a block of bytes that belongs to someone else, and refuse if it does not fit.

Search words: bounds check, memcpy, byte order

## Versions

- **A**: a function call with its own range check for each number
- **B**: the same check for each number, but in the loop itself
- **C** `mesen2-062`: one check for the whole list, then one copy of all bytes. Not if the bytes of a number have another order there than in the processor.
- **D** `h2o-070`: one check for the whole list, then a loop that converts and stores each number
- **E** `h2o-070`: one check for the whole list, then a loop that moves two vector registers of 16 bytes in each round. Not if the bytes of a number have another order there than in the processor.

## Go straight to

- size: up to about 20 numbers: **E** (`h2o-070`). Gain over A 1.30-4.0x, B 1.31-2.4x, C 1.05-1.48x, D 1.06-1.52x.
  - If the bytes of a number have another order there than in the processor: **D** (`h2o-070`). Gain over A 1.21-2.6x, B 1.11-1.68x.
- size: about 200 to 5,000 numbers: **D** (`h2o-070`). Gain over A 11-20x, B 1.13-1.61x, C 0.98-1.01x, E 1.09-1.33x.
- size: about 500,000 numbers: **B**. Gain over A 14-15x, C 1.69-1.84x, D 1.70-1.84x, E 1.05-1.14x.
- Anything else: **D** (`h2o-070`), the best over all measured cases without special needs. Gain over A 1.21-20x.

## Notes

- See the path `numbers-lowered-into-shared-memory` if the compiler must assume that both places overlap.
- If the list does not fit, A and B have already written its beginning; C, D and E have written nothing.
- C and D become the same call of the copy function of the C library here. Up to 200,000 numbers it was the fastest way. For 2 MB it took as long as stores that go past the cache, so B and E were faster while both places were in the cache.
