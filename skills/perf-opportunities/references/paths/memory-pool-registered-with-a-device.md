# Memory pool registered with a device

Problem: Make a pool of buffers of 2 KB, which lies in large pages of 2 MB, known to a device that keeps a few address translations and reads the others from memory. All figures are counted, none is a time.

Search words: rdma, memory region, iommu, dma, hugepages

## Versions

- **A**: the pool is made known in pieces of 4 KB
- **B**: in pieces of 64 KB, first and last piece rounded outwards. Not if the device must not be able to reach other data in the same large pages.
- **C** `dpdk-150`: in whole large pages of 2 MB; the start is rounded down, the end up. Not if the device must not be able to reach other data in the same large pages.
- **D**: the pool begins and ends at borders of large pages of its own and is made known in whole ones. Not if the pool cannot get large pages that hold nothing else.

## Go straight to

- use: packets that need a translation the device does not hold (fewest per 1,000 packets): **D**.
  - If the pool cannot get large pages that hold nothing else: **C** (`dpdk-150`). Gain over A 51-72x, B 50-70x.
    - If the device must not be able to reach other data in the same large pages: **A**.
- use: entries to be made at the start (fewest entries): **D**. Gain over A 512x, B 32x, C 1.02-1.25x.
  - If the pool cannot get large pages that hold nothing else: **C** (`dpdk-150`). Gain over A 410-504x, B 26-32x.
    - If the device must not be able to reach other data in the same large pages: **A**.
- use: other data within reach of the device (fewest bytes): **A**.

## Notes

- Nothing was timed: translations were counted in a model, a device that keeps 64 or 1,024 of them and drops the one used longest ago.
- Missed translations for 1,000 packets, 65,536 buffers in random order, a device that keeps 64: A 999, B 970, C 14, D 0. With 4,096 buffers: A 984, B 519, C and D 0.
- If the buffers freed last are used again at once and the device keeps 1,024 translations, no version missed any.
- B and C let the device reach up to 64 KB and up to 2 MB of other data.
- Not exactly the same result: within the memory outside of the pool that the device can reach.
