# Partly filled blocks

Problem: Add up what the ids of a block of 8 name, when a block often holds fewer than 8.

Search words: sentinel, embedding

## Versions

- **A**: the unused places hold a marker; the marker is searched for to get the count, then a loop
- **B**: each place is tested for the marker inside the loop
- **C**: the count is stored beside the block; a loop up to the count
- **D** `embree-052`: the count is stored and unused places hold a valid id; all 8 are read, and the count masks the sum
- **E** `box2d-029`: unused places name an extra entry of the table that is zero; all 8 are read, no test
- **F**: a marker, and a gather with a mask. Needs AVX2.
- **G** `embree-052`: stored count and valid ids, a gather of all 8, masked by the count. Needs AVX2.
- **H** `box2d-029`: the extra zero entry and a gather without a mask. Needs AVX2.

## Go straight to

- size: about 1,000 blocks; hits: 1 to 8 ids in a block: **C**. Gain over A 1.55-1.80x, B 1.84-2.1x, D 1.22-1.92x, E 1.17-1.85x, F 1.26-1.38x, G 1.32-1.59x, H 1.26-1.31x.
- size: tens of thousands of blocks or more; hits: 1 to 8 ids in a block: **H** (`box2d-029`). Gain over A 2.2-5.2x, B 1.42-1.67x, C 1.51-2.7x, D 1.41-2.9x, E 0.91-1.47x, F 1.00-1.07x, G 1.05-1.21x.
  - On a processor without AVX2: **E** (`box2d-029`). Gain over A 3.1-5.7x, B 1.51-1.66x, C 1.72-2.9x, D 1.75-3.1x.
- hits: all blocks full: **C**. Gain over A 1.02-2.0x, B 1.12-1.65x, D 0.90-1.50x, E 0.90-1.44x, F 0.95-1.05x, G 0.97-1.20x, H 0.92-0.99x. Slower than E in "30000 blocks, all full, table of 4096, ns per block" (compiled for plain x86-64).
- Anything else: **E** (`box2d-029`), the best over all measured cases without special needs. Gain over A 0.84-5.7x. Slower than A in "1000 blocks, 1 to 8 ids, table of 4096, ns per block" (compiled with AVX-512).

## Notes

- With about 1,000 blocks that come again and again the processor learns their counts, which helps the loops; do not take such a test for the real use.
