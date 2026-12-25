# Linked chain cycle guard

Problem: Follow a chain of links from untrusted data, add up the sizes, and refuse a chain that runs in a circle.

Search words: visited set, tortoise, denial of service

## Versions

- **A**: a hash set of the nodes that were visited
- **B**: one bit for each node of the data, set when it is visited. Not if the nodes have no numbers of their own.
- **C** `capnp-001`: the size of each node is taken off a budget; the walk stops when it is used up. Not if no honest chain may be refused.
- **D** `netty-011`: a second pointer follows at half speed; if the two meet, the chain is a circle

## Go straight to

- size: any: **D** (`netty-011`). Gain over A 2.8-42x, B 1.00-8.1x, C 0.89-1.13x. Slower than C in "chain of 8 nodes, shuffled in memory" (compiled with AVX-512).

## Notes

- See the path `tree-of-links-from-untrusted-data` if a node has more than one link.
- The budget goes round in a circle until it is used up: with a real circle and room to spare it is several times slower than D.
- Take at least 1 off the budget for each node, or a circle of nodes with size 0 never ends.
- B clears one bit for each node of the whole data at each walk: too much if short chains start in large data.
- No version tests where a link leads: refuse a link that points outside the data.
- Not exactly the same result: within long honest chains: C refuses those whose sizes add up to more than its budget, the others none.
