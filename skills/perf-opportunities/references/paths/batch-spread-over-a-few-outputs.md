# Batch spread over a few outputs

Problem: Hand each item of a batch to the list of its output; a list is sent when it holds 32 items.

Search words: demultiplex, dispatch, scatter, burst, routing

## Versions

- **A**: each item is appended to the list of its output, one after the other
- **B** `dpdk-052`: the output of the last item is taken as a guess and compared with each item; if the whole batch goes there and its list is empty, the array of the batch itself is sent; else the first run is copied as a block and the rest goes one by one
- **C** `h2o-027`: neighbours with the same output are found first, each run is copied as a block
- **D** `meshopt-078`: the items are counted for each output, put in order in one array, and each group is copied as a block

## Go straight to

- order: nearly all items of a batch go to one output, and it stays the same for many batches: **B** (`dpdk-052`). Gain over A 1.97-2.2x, C 0.97-1.05x, D 3.7-10x.
- order: runs of about 8 items for one output: **A**. Gain over B 0.93-1.00x, C 0.90-1.02x, D 1.74-4.1x. Slower than C in "8 outputs, runs of about 8" (compiled with AVX-512).
- order: items in any mix: **A**. Gain over B 0.87-1.31x, C 1.62-2.1x, D 1.76-7.6x. Slower than B in "256 outputs, any mix" (compiled for plain x86-64).
- Anything else: **B** (`dpdk-052`), the best over all measured cases without special needs. Gain over A 0.76-2.2x. Slower than A in "256 outputs, any mix" (compiled with AVX-512).

## Notes

- See the path `results-for-several-consumers` if all items are there before the first one is handed on.
- B gives the array of the batch away: the caller must take another empty one for the next batch. It may do so only if the batch holds as many items as a list that is sent; a shorter one is copied.
- In B, C and D a list needs room for nearly 32 items more than it sends, because a block can go beyond the limit.
- Not exactly the same result: within the order in which lists of different outputs are sent: D changes it; the order for one output stays.
