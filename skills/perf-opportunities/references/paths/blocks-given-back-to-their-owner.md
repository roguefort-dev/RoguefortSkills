# Blocks given back to their owner

Problem: Threads give memory blocks or messages back to the one thread that owns them.

Search words: compare-and-swap, splice, lock-free, mpsc

## Versions

- **A**: a list behind a lock; the owner takes the lock again for each block that it takes out
- **B** `dolphin-324`: a lock for each block given back; the owner swaps the whole list for an empty one
- **C**: compare-and-swap for each block on both sides, with a count of changes beside the head
- **D** `mimalloc-015`: compare-and-swap to give a block back; the owner takes the whole chain with one exchange
- **E** `folly-115` + `mimalloc-015`: 16 blocks are linked in private and attached with one compare-and-swap; the owner takes the whole chain. Not if each block must reach the owner at once.

## Go straight to

- size: any: **E** (`folly-115` + `mimalloc-015`). Gain over A 3.1-85x, B 1.90-66x, C 2.2-26x, D 1.50-23x.
  - If each block must reach the owner at once: **D** (`mimalloc-015`). Gain over A 2.0-5.5x, B 1.24-4.7x, C 0.94-1.66x.

## Notes

- The owner gets the blocks newest first. If the order matters, turn the chain once after the exchange.
- In E a thread must also hand over a group that is not full when it stops or waits.
- A list from which single blocks are taken without a lock (C) needs the count of changes; one that is only taken as a whole does not.
- Not exactly the same result: within the order of the blocks.
