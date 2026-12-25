# Links of consumed nodes

Problem: Items pass through a linked queue in a language with a garbage collector that treats young and old objects differently.

Search words: ring buffer, generational, garbage collection, write barrier

## Versions

- **A**: a consumed node still points to the next one
- **B** `caffeine-055`: the link of a node is cut when it is consumed
- **C** `seastar-001`: a ring of slots, no nodes. Not if the number of waiting items has no known limit.

## Go straight to

- use: objects become old after one young collection (fewest nodes of 1000): **C** (`seastar-001`).
  - If the number of waiting items has no known limit: **B** (`caffeine-055`). Gain over A 1.99-1053x.
- use: objects become old only after several young collections (fewest nodes of 1000): **A**.

## Notes

- See the path `stores-of-young-objects-into-old-ones` if the store of the collector itself is to be made cheaper.
- The numbers are nodes moved to the old generation in a model of a collector, not times. One dead node that has become old keeps the next one alive, and so on.
- A reader that walks the queue must know that a cut link means "consumed" and not "end".
