# Rules for trees of several levels

Problem: For each node of an expression find the first rule whose pattern of two or three levels fits; a condition on the constants is tested last.

Search words: pattern matching, decision tree, e-graph, optimizer

## Versions

- **A**: one rule after the other is compared with the tree
- **B** `nats-002`: a list of rules for each operation
- **C** `wasmtime-040`: a table by the operation of the node and those of both inputs leads to the list of rules that can still fit. Takes more memory.
- **D** `mesa-002`: each node gets the number of the set of patterns that fit it, from a table with the numbers of its inputs; the number leads to the few rules. Not if a node can come before its inputs, or if inputs change without a new pass over their users. Takes more memory.

## Go straight to

- size: up to a hundred rules: **C** (`wasmtime-040`). Gain over A 13-45x, B 5.0-8.7x, D 0.90-1.92x. Slower than D in "100 rules of three levels, 100000 nodes" (compiled with AVX-512).
  - If memory is tight: **B** (`nats-002`). Gain over A 2.7-5.2x.
- size: hundreds of rules: **D** (`mesa-002`). Gain over A 55-89x, B 8.9-14x, C 1.19-2.0x.
  - If a node can come before its inputs, or if inputs change without a new pass over their users: **C** (`wasmtime-040`). Gain over A 42-47x, B 6.9-7.9x.
    - If memory is tight: **B** (`nats-002`). Gain over A 5.9-6.4x.
- Anything else: **B** (`nats-002`), the best over all measured cases without special needs. Gain over A 2.7-6.4x.

## Notes

- See the path `rules-for-a-tree-node` if the rules look at the node and its children only.
- The table of C grows with the third power of the number of operations (12 here).
- The number of sets in D can explode with deep patterns; leave out what no pattern asks for at this place. Its tables were the largest with hundreds of rules, those of C with a dozen.
- Making the tables was not timed.
