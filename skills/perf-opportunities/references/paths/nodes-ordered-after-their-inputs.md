# Nodes ordered after their inputs

Problem: Put all nodes of a graph without cycles into an order in which every node comes after all of its inputs.

Search words: topological sort, in-degree

## Versions

- **A**: rounds over the list of nodes until all are done; the finished nodes are in an ordered set
- **B**: the same rounds with a hash set
- **C** `curl-015`: the same rounds with one byte for each node. Not if the nodes have no small numbers.
- **D** `curl-015`: the same rounds with one bit for each node. Not if the nodes have no small numbers.
- **E**: each node counts its inputs that are not done; a node goes into the queue when its count reaches zero. Not if the nodes have no small numbers.

## Go straight to

- order: the list already has inputs before their users: **C** (`curl-015`). Gain over A 8.0-48x, B 8.2-9.6x, D 1.11-1.60x, E 3.9-7.5x.
  - If the nodes have no small numbers: **B**. Gain over A 0.93-5.0x.
- order: the list has users before their inputs; size: about 24 nodes: **E**. Gain over A 9.3-10x, B 5.3x, C 1.32-1.41x, D 1.51-1.56x.
  - If the nodes have no small numbers: **B**. Gain over A 1.75-1.93x.
- order: the list has users before their inputs; size: 1,000 nodes: **E**. Gain over A 197-208x, B 35-36x, C 12x, D 13x.
  - If the nodes have no small numbers: **B**. Gain over A 5.5-6.0x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.93-6.0x.

## Notes

- See the path `nodes-behind-shared-inputs` if only the nodes behind one node are wanted.
- With a cycle the rounds never end. Stop when a round finishes no node. E ends, but leaves out the nodes of the cycle.
- Not exactly the same result: within the choice of the order: every version gives a valid one, but not always the same.
