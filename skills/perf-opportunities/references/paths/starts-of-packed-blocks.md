# Starts of packed blocks

Problem: Find where block i of a file starts and ends, from a table in memory with the start of each packed block.

Search words: offset table, seek table, block index

## Versions

- **A**: a start of eight bytes for each block
- **B** `pebble-039`: a start for every 16 blocks, and 20 bits for the distance of each block from it. Not if a packed block can be larger than 64 KB.
- **C** `pebble-039` + `tantivy-039`: the same, but start and end of a block are cut from one load. Not if a packed block can be larger than 64 KB.
- **D** `pebble-039`: one line of 64 bytes holds a start and the distances of the 22 blocks behind it. Not if a packed block can be larger than 64 KB.
- **E** `pebble-037`: a start for every 32,768 blocks, and four bytes for the distance of each block from it. Not if a packed block can be larger than 64 KB.
- **F** `duckdb-070`: for every 32 blocks a start and the smallest number of bits that holds their distances
- **G** `nats-046`: a start for every 16 blocks; the sizes stand behind it in groups of 7 bits and are added up

## Go straight to

- size: a table that fits into the first cache; order: any: **A**. Gain over B 1.72-14x, C 1.76-13x, D 3.1-67x, E 1.29-9.2x, F 2.5-24x, G 12-171x.
- size: larger tables; order: rising block numbers: **A**. Gain over B 7.7-13x, C 7.0-12x, D 36-61x, E 5.1-8.4x, F 13-22x, G 135-227x.
- size: 200,000 blocks or more; order: any; use: no question waits for the answer to the one before: **A**. Gain over B 0.94-1.49x, C 0.87-1.43x, D 1.08-3.7x, E 0.89-1.01x, F 1.27-2.7x, G 7.5-27x. Slower than C in "8000000 blocks, any order" (compiled for plain x86-64), E in "200000 blocks, any order" (compiled with AVX-512).
- size: 200,000 blocks; order: any; use: each question depends on the answer to the one before: **E** (`pebble-037`). Gain over A 1.61-1.62x, B 1.09-1.10x, C 1.11-1.15x, D 1.40-1.41x, F 1.76x, G 5.4-5.5x.
  - If a packed block can be larger than 64 KB: **A**. Gain over F 1.09x, G 3.3-3.4x.
- size: millions of blocks; order: any; use: each question depends on the answer to the one before: **B** (`pebble-039`). Gain over A 2.1-2.2x, C 1.02x, D 1.08-1.09x, E 1.37x, F 1.43-1.48x, G 2.3-2.4x.
  - If a packed block can be larger than 64 KB: **F** (`duckdb-070`). Gain over A 1.46-1.50x, G 1.61-1.63x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `two-columns-that-step-alike` if two rising columns are stored and mostly make the same step.
- The gain in memory is the reason to leave A: B needs about 3 bytes for a block, E about 4. In time only large tables gain, and there mostly when a question waits for the answer to the one before.
- Here every block was asked for on its own, also in rising order. A loop that unpacks a whole group at once was not measured.
- The starts must rise. If a block in the middle can grow or move, all distances behind it in its group change.
- Test the limit when the table is built: 15 blocks together must stay below 1 MB in B and C, 22 below 2 MB in D, 32,768 below 4 GB in E.
