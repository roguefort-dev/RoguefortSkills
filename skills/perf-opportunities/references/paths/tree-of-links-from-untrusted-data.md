# Tree of links from untrusted data

Problem: Walk a tree of links from untrusted data, add up the sizes, and stop if the links do not form a tree.

Search words: cycle, depth limit, visited set, iterative, cycle detection

## Versions

- **A**: a hash set of the nodes that were visited
- **B**: one bit for each node of the data, set when it is visited. Not if the nodes have no numbers of their own.
- **C** `capnp-001`: the size of each node is taken off a budget; the walk stops when it is used up. Not if shared parts must be found, or no large honest tree may be refused.

## Go straight to

- size: any: **C** (`capnp-001`). Gain over A 3.8-13x, B 1.22-1.27x.
  - If shared parts must be found, or no large honest tree may be refused: **B**. Gain over A 3.0-10x.
    - If the nodes have no numbers of their own: **A**.

## Notes

- See the path `linked-chain-cycle-guard` if each node has one link only.
- Take at least 1 off the budget for each node, or a circle of nodes with size 0 never ends.
- No version tests where a link leads: refuse a link that points outside the data.
- If the links run in a circle, the list of open nodes in C can grow until the budget is used up.
- Not exactly the same result: within parts that two parents share, and very large trees: A and B refuse a shared part, C counts it once for each parent and refuses only what exceeds the budget.
