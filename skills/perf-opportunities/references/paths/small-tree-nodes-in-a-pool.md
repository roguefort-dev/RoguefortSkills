# Small tree nodes in a pool

Problem: Nodes of 40 bytes of a search tree come from a pool; choose how far apart the pool places them.

Search words: allocator, slab, cache line, padding, alignment

## Versions

- **A**: a header on a cache line of its own, the node rounded up to a line, and one more line to spread over memory channels: 192 bytes for a node
- **B**: header line and node line: 128 bytes
- **C** `haproxy-057`: no header, each node at the start of a cache line: 64 bytes. Not if each piece must say in front of itself to which pool it belongs.
- **D** `dpdk-086`: a header of 8 bytes and the node, one piece right behind the other: 48 bytes
- **E** `dpdk-086` + `sqlite-079`: nodes cut from large blocks without a header: 40 bytes. Not if each piece must say in front of itself to which pool it belongs.

## Go straight to

- size: about 1,000 nodes, which the near caches hold: **A**. Gain over B 1.00-1.13x, C 0.99-1.04x, D 0.86-1.02x, E 0.79-1.01x. Slower than D in "1,000 nodes, places in order: 1,000 neighbours" (compiled for plain x86-64), E in "1,000 nodes, places in random order: 1,000 neighbours" (compiled for plain x86-64).
- size: 40,000 nodes or more; order: neighbours in the tree were taken one after the other from a new pool: **D** (`dpdk-086`). Gain over A 1.09-2.8x, B 1.14-2.4x, C 0.97-1.85x, E 0.70-1.11x. Slower than E in "a million nodes, places in order: 1,000 neighbours" (compiled with AVX-512).
- size: 40,000 nodes or more; order: the pool gives places in random order, as after a long run; use: look-ups, or nodes that come and go: **A**. Gain over B 0.99-1.09x, C 0.90-0.94x, D 0.95-1.01x, E 0.90-0.97x.
- size: 40,000 nodes or more; order: the pool gives places in random order, as after a long run; use: walks from neighbour to neighbour: **D** (`dpdk-086`). Gain over A 1.11-1.29x, B 1.12-1.29x, C 1.04-1.08x, E 0.94-1.00x.
- use: memory counts (fewest MB): **E** (`dpdk-086` + `sqlite-079`). Gain over A 4.8x, B 3.2x, C 1.60x, D 1.20x.
  - If each piece must say in front of itself to which pool it belongs: **D** (`dpdk-086`). Gain over A 4.0x, B 2.7x.
- Anything else: **D** (`dpdk-086`), the best over all measured cases without special needs. Gain over A 0.98-2.8x.

## Notes

- See the path `small-objects-from-a-block` if all nodes are given up together.
- See the path `short-references-to-objects` if the links in the nodes could be shorter.
- One thread was measured. If several cores write nodes that share a cache line, D and E can lose; then C keeps them apart.
- D and E place nodes at multiples of 8 bytes only. A type that needs more cannot use them.
- Large buffers for a device, or objects that cores hand to each other, are another matter: there a line of their own is right.
