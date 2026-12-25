# Matrix product

Problem: Multiply two matrices of 32-bit floats on a graphics processor.

Search words: gemm, groupshared, subgroup broadcast, compute shader

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a lane for each result, in groups of 8 by 8; every lane loads its row and its column
- **B**: the same in groups of 64 by 1
- **C** `cmsisdsp-005`: 4 by 4 results for each lane, loaded number by number
- **D** `cmsisdsp-005`: 4 by 4 results for each lane, loaded as vectors of four
- **E** `ncnnvk-039`: a group of 8 by 8 lanes loads tiles of 8 by 8 into shared memory and multiplies from there; one result for each lane
- **F** `ncnnvk-039`: the same with 16 by 16 lanes and tiles of 16 by 16
- **G** `ncnnvk-039` + `cmsisdsp-005`: tiles of 32 by 32 in shared memory, and 4 by 4 results for each of 64 lanes
- **H** `ncnnvk-033`: the lanes of a subgroup of 64 load one number each of both tiles and fetch the others with subgroupShuffle; one result for each lane
- **I** `ncnnvk-033`: the same with subgroups of 32
- **J** `ncnnvk-033` + `cmsisdsp-005`: shuffles with 4 by 4 results for each lane, subgroups of 64
- **K** `ncnnvk-033` + `cmsisdsp-005`: the same with subgroups of 32
- **L** `cmsisdsp-005`: one column and 8 rows for each lane, subgroups of 64; all lanes load the same numbers of the left matrix
- **M** `cmsisdsp-005`: the same with subgroups of 32
- **N** `ncnnvk-033` + `cmsisdsp-005`: one column and 8 rows for each lane, subgroups of 64; each number of the left matrix is loaded by one lane and handed to all with subgroupBroadcast
- **O** `ncnnvk-033` + `cmsisdsp-005`: the same with subgroups of 32

## Go straight to

- shape: all sides of about 500 to 1,000: **O** (`ncnnvk-033` + `cmsisdsp-005`). Gain over A 3.2-3.3x, B 5.8-6.1x, C 1.84-2.1x, D 1.83-3.0x, E 2.8-2.9x, F 1.64-1.83x, G 1.06-1.21x, H 9.9-11x, I 6.0-6.8x, J 4.4-11x, K 1.59-2.2x, L 1.10-1.96x, M 1.94-1.95x, N 1.17-1.69x.
- shape: a short inner side of about 32: **K** (`ncnnvk-033` + `cmsisdsp-005`). Gain over A 3.4x, B 5.3x, C 1.54x, D 1.18x, E 3.7x, F 2.3x, G 1.30x, H 13x, I 5.2x, J 4.9x, L 1.73x, M 1.45x, N 1.19x, O 1.20x.
- Anything else: **O** (`ncnnvk-033` + `cmsisdsp-005`), the best over all measured cases without special needs. Gain over A 2.8-3.3x.

## Notes

- See the path `matrix-product-by-tile-size` for the number of results that a lane computes.
- See the path `order-of-tiles-that-load-once` if the matrices are larger than the cache.
- See the path `matrix-product-in-16-bits` if the numbers may be rounded to 16 bits.
- See the path `multiply-large-matrices` if the processor does the work.
- The versions with subgroups need a fixed subgroup size and full subgroups. The sides must be multiples of the tile, or the end needs code of its own.
- Not exactly the same result: within rounding: the compiler can fuse products and sums in one version and not in another.
