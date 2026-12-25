# Block of results that does not fit the registers

Problem: A matrix product on a graphics processor computes so large a block of results in each lane that the compiler moves values to scratch memory.

Search words: spill, register pressure, vgpr, driver statistics

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: 16 rows by 16 columns for each lane, which spills
- **B**: 16 rows by 12 columns, which spills too
- **C** `ggmlvk-061`: 16 rows by 8 columns, about the largest block that fits
- **D** `ggmlvk-061`: 8 rows by 8 columns, which leaves registers free

## Go straight to

- size: any: **D** (`ggmlvk-061`). Gain over A 14-20x, B 7.2x, C 1.75-1.93x.

## Notes

- See the path `matrix-product-by-tile-size` if no version spills.
- Whether a kernel spills stands in the statistics of the driver: look for scratch memory.
- All versions here were built without fused products and sums. With them the tested driver made kernels with wrong sums out of the blocks that spill, so compare the results.
