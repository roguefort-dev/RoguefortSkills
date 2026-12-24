# Nodes ordered after their inputs

Problem: Put all nodes of a graph without cycles into an order in which every node comes after all of its inputs.

## Versions

- **A**: rounds over the list of nodes until all are done; the finished nodes are in an ordered set
- **B**: the same rounds with a hash set
- **C** `curl-015`: the same rounds with one byte for each node. Not if the nodes have no small numbers.
- **D** `curl-015`: the same rounds with one bit for each node. Not if the nodes have no small numbers.
- **E**: each node counts its inputs that are not done; a node goes into the queue when its count reaches zero. Not if the nodes have no small numbers.

## Go straight to

- order: the list already has inputs before their users: **C** (`curl-015`). Gain over A 6.5-46x, B 12-18x, D 1.05-1.56x, E 5.2-7.4x.
  - If the nodes have no small numbers: **B**. Gain over A 0.55-2.6x. Slower than A in "order of 24 nodes, good order: ns per node" (compiled for plain x86-64).
- order: the list has users before their inputs; size: about 24 nodes: **C** (`curl-015`). Gain over A 6.1-7.3x, B 9.3-11x, D 1.05-1.17x, E 0.98-1.12x.
  - If the nodes have no small numbers: **A**. Gain over B 1.52-1.54x.
- order: the list has users before their inputs; size: 1,000 nodes: **E**. Gain over A 193-195x, B 126-132x, C 10-11x, D 12x.
  - If the nodes have no small numbers: **B**. Gain over A 1.48-1.53x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `nodes-behind-shared-inputs` if only the nodes behind one node are wanted.
- With a cycle the rounds never end. Stop when a round finishes no node. E ends, but leaves out the nodes of the cycle.
- Not exactly the same result: within the choice of the order: every version gives a valid one, but not always the same.
