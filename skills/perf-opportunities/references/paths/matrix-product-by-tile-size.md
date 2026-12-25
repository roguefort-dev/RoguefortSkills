# Matrix product by tile size

Problem: A matrix product on a graphics processor computes a block of neighbouring results in each lane; choose the size of the block.

Search words: gemm, register pressure, unroll and jam, vgpr

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one result for each lane
- **B** `cmsisdsp-005`: 2 rows by 2 columns, loaded number by number
- **C** `cmsisdsp-005`: 1 row by 4 columns, loaded as vectors of four, as in all that follow
- **D** `cmsisdsp-005`: 2 rows by 4 columns
- **E** `cmsisdsp-005`: 4 rows by 4 columns
- **F** `cmsisdsp-005`: 8 rows by 4 columns
- **G** `cmsisdsp-005`: 4 rows by 8 columns
- **H** `cmsisdsp-005`: 8 rows by 8 columns
- **I** `cmsisdsp-005`: 8 rows by 16 columns, which nearly fills the registers
- **J** `cmsisdsp-005`: 16 rows by 8 columns, which nearly fills the registers
- **K** `cmsisdsp-005`: 8 rows by 16 columns, with subgroups of 32 lanes and not 64
- **L** `cmsisdsp-005`: 16 rows by 8 columns, with subgroups of 32 lanes and not 64

## Go straight to

- shape: all sides of about 1,000: **K** (`cmsisdsp-005`). Gain over A 3.0x, B 1.62x, C 2.0x, D 2.6x, E 2.6x, F 3.0x, G 1.33x, H 1.23x, I 1.43x, J 1.57x, L 1.20x.
- shape: a left matrix of about 4,000 x 4,000 and a right one of 64 columns: **G** (`cmsisdsp-005`). Gain over A 16x, B 15x, C 1.64x, D 1.97x, E 1.44x, F 1.79x, H 1.44x, I 2.0x, J 1.99x, K 1.46x, L 1.34x.
- Anything else: **G** (`cmsisdsp-005`), the best over all measured cases without special needs. Gain over A 2.2-16x.

## Notes

- See the path `block-of-results-that-does-not-fit-the-registers` if the compiler moves values to scratch memory.
- See the path `matrix-product` if the lanes can share what they load.
- Each lane loads its rows and columns for itself here.
- Not exactly the same result: within rounding: the compiler can fuse products and sums in one version and not in another.
