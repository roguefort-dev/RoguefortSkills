# Stages of a graph fed in batches

Problem: Items flow in batches through a graph of processing stages whose branches meet again; choose which waiting stage runs next.

Search words: scheduler, topological order, dataflow, packet graph, bitmap

## Versions

- **A**: waiting stages stand in a queue and run in the order in which they got their first item
- **B** `dpdk-130`: the stages are numbered so that each comes after its inputs; a bitmap marks the waiting ones, and the lowest one runs. Not if the graph has a loop.
- **C**: the stage with the most waiting items runs

## Go straight to

- size: a few items enter at once: **B** (`dpdk-130`). Gain over A 1.01-1.17x, C 1.27-1.86x.
  - If the graph has a loop: **A**. Gain over C 1.22-1.67x.
- size: about 32 items enter at once: **B** (`dpdk-130`). Gain over A 0.99-1.35x, C 1.09-1.61x.
  - If the graph has a loop: **A**. Gain over C 1.01-1.19x.
- size: hundreds of items enter at once: **A**. Gain over B 0.90-1.04x, C 0.88-1.05x. Slower than B in "256 items enter at once, small stages" (compiled for plain x86-64), C in "256 items enter at once, small stages" (compiled for plain x86-64).
- use: the number of visits counts, because a visit costs a lot (fewest per batch): **B** (`dpdk-130`). Gain over A 1.28-1.79x, C 1.21-1.90x.
  - If the graph has a loop: **A**. Gain over C 0.95-1.06x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The more a visit costs by itself (code and tables that must be loaded), the more B gains; with cheap stages it can tie.
- The numbers of the stages are worked out once, when the graph is made. With more stages than bits in a word the bitmap needs several words.
- Not exactly the same result: within the order in which the items pass a stage and leave the graph; it matters if a stage keeps a state that its items change.
