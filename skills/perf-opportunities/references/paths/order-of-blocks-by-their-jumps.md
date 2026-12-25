# Order of blocks by their jumps

Problem: Put the blocks of a function into an order in which few jumps are taken.

Search words: block layout, branch probability, profile guided

## Versions

- **A**: the order of the source
- **B** `haproxy-085`: neighbouring parts of the order change places as long as fewer jumps are taken, beginning with the order of the source. Not if nobody has counted how often each block and each edge runs.
- **C** `haproxy-085`: the same, beginning with a reverse postorder. Not if nobody has counted how often each block and each edge runs.
- **D**: a reverse postorder that takes the usual successor last. Not if nobody has counted how often each block and each edge runs.
- **E** `haproxy-085` + `mesen2-051`: the order of the source, but blocks that run in fewer than 1 of 100 calls go to the end. Not if nobody has counted how often each block and each edge runs.
- **F**: the most frequent edges are taken first, and each one joins two chains of blocks if it leads from the end of one to the start of the other. Not if nobody has counted how often each block and each edge runs.

## Go straight to

- use: the number of taken jumps counts (fewest of 100 successors): **F**. Gain over A 1.10-1.32x, B 1.00-1.03x, C 1.00-1.03x, D 1.09-1.34x, E 1.10-1.32x.
  - If nobody has counted how often each block and each edge runs: **A**.
- use: the bytes of code that a usual run reads count (fewest lines): **F**. Gain over A 1.10-1.11x, B 1.06-1.08x, C 1.06-1.07x, D 1.08-1.10x, E 1.04-1.07x.
  - If nobody has counted how often each block and each edge runs: **A**.

## Notes

- The jumps are counted, not timed.
- The search of B and C took dozens of times as long as the chains of F for a dozen blocks, and more than a thousand times as long from 60 blocks on.
- Not exactly the same result: within the order of the blocks; the function does the same.
