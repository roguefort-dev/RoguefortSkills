# Sorted ids in few bytes

Problem: Keep a sorted list of different 32-bit ids and read all of them in order.

Search words: roaring, bit packing, varint, inverted index

## Versions

- **A**: an array of 4-byte numbers
- **B** `postgresql-019`: the step from each id to the next in groups of seven bits; the eighth bit says that more follow
- **C** `pebble-037`: for each 128 ids the first one, and the distances of all from it in 1, 2 or 4 bytes
- **D** `duckdb-070`: for each 32 ids the steps in as many bits as the largest of them needs
- **E** `folly-156`: one byte with the lengths of four steps, then their bytes; a table and a byte shuffle unpack four at once. Not if the processor has no byte shuffle (SSSE3).
- **F** `croaring-001`: ids with the same upper 16 bits form a chunk: a list of the lower halves, or a bitmap if there are more than 4,096
- **G** `lucene-145` + `duckdb-070`: for each 128 ids the steps in so few bits that at most 7 do not fit; the upper bits of those follow with their places
- **H** `lucene-145` + `duckdb-070` + `croaring-001`: the same, but a block whose ids lie close together is stored as one bit for each possible id

## Go straight to

- use: the time to read counts: **A**. Gain over B 1.96-19x, C 0.78-1.68x, D 2.4-9.9x, E 1.40-5.2x, F 1.25-12x, G 2.2-8.0x, H 2.4-11x. Slower than C in "read 4000, steps about 1000" (compiled for plain x86-64).
- use: the time to write counts: **A**. Gain over B 5.5-35x, C 0.56-16x, D 4.5-22x, E 5.3-23x, F 0.99-13x, G 11-61x, H 11-64x. Slower than C in "write 2000000, 2 of 3 ids present" (compiled with AVX-512).
- use: the size counts; shape: steps of about the same size (fewest bytes per id): **D** (`duckdb-070`). Gain over A 2.2-9.8x, B 0.84-2.5x, C 1.74-5.1x, E 1.18-3.1x, F 1.24-4.9x, G 0.96-1.04x, H 0.96-1.04x. Slower than B in "size of 100, steps about 60" (compiled for plain x86-64).
- use: the size counts; shape: mostly neighbours, one step in 10 up to 1,000 (fewest bytes per id): **B** (`postgresql-019`). Gain over A 3.7x, C 1.90-1.91x, D 1.11-1.25x, E 1.22-1.36x, F 1.86-2.1x, G 1.06-1.25x, H 1.06-1.25x.
- use: the size counts; shape: small steps, one in 40 up to 2,000 (fewest bytes per id): **G** (`lucene-145` + `duckdb-070`). Gain over A 6.3-8.9x, B 1.62-2.3x, C 3.3-4.6x, D 1.67-2.0x, E 2.3-2.8x, F 3.7-4.5x, H 1.00x.
- use: the size counts; shape: two of three possible ids are present (fewest bytes per id): **H** (`lucene-145` + `duckdb-070` + `croaring-001`). Gain over A 9.5-18x, B 2.4-4.6x, C 2.6-4.8x, D 0.95-1.28x, E 3.4-5.7x, F 0.86-8.8x, G 1.00-1.21x. Slower than F in "size of 2000000, 2 of 3 ids present" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `append-to-a-packed-list-of-ids` if ids are added at the end of a packed list.
- See the path `rising-time-stamps-in-packed-blocks` for 64-bit numbers of which single ones are read.
- See the path `add-many-ids-to-a-set` if ids are added in any order.
- See the path `numbers-as-differences-in-blocks` if the numbers are not sorted.
- These lists lay in memory. If they come from a disk or a network, or if they do not fit into memory otherwise, the size decides more than the time to unpack.
- Among the packed forms C, E and F were the quick ones to read in the plain build, and C and F with AVX-512. D and G are the small ones; E lies between them in size.
- Only whole lists are read and written here. To find a single id, keep the first id of each block beside its place.
- All packed forms trust their bytes. For lists from strangers test each length before you read.
