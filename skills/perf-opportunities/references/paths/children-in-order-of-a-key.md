# Children in order of a key

Problem: Walk a tree and visit the children of each node in the order of a key that changes from time to time.

Search words: tree traversal, ordered iteration, visible

## Versions

- **A**: a new list for each node, sorted, then the recursion
- **B** `bevy-110`: one list for all levels: each call appends its children, sorts that part and cuts the list back at the end
- **C** `abseil-095` + `meshopt-088`: a buffer for 8 children in the stack frame, a new list for larger families
- **D** `bevy-110`: the shared list, but a family that is in order already is walked where it lies
- **E**: no recursion: one stack; the children of a node are pushed in reverse and sorted downwards

## Go straight to

- order: keys all equal or nearly in order: **D** (`bevy-110`). Gain over A 1.37-10x, B 1.07-1.87x, C 1.22-2.2x, E 0.90-1.46x. Slower than E in "200000 nodes, chains, equal keys" (compiled with AVX-512).
- order: random keys: **E**. Gain over A 1.23-9.1x, B 1.03-1.52x, C 1.14-1.55x, D 0.85-1.20x. Slower than D in "1000 nodes, chains, random keys" (compiled for plain x86-64).
- Anything else: **D** (`bevy-110`), the best over all measured cases without special needs. Gain over A 1.23-10x.

## Notes

- Equal keys keep the order of the children in all versions; the sorts must be stable for that.
- A to D use a stack frame for each level: a chain of many thousand nodes can run out of stack, E cannot.
