# Facts about a deep tree

Problem: Give every node of a tree a fact, such as its type, that follows from the facts of its children.

Search words: type check, post-order, recursion, bottom-up

## Versions

- **A**: at each node a function walks the whole part of the tree below it to work out the type
- **B** `embree-016`: the recursive call returns the type of the child with its result, and the node uses it
- **C**: a map from the address of a node to its type, filled at the first question
- **D** `postgresql-111`: a field in each node keeps the type after the first question

## Go straight to

- size: any; shape: chains and balanced trees: **B** (`embree-016`). Gain over A 1.30-46x, C 2.5-3.5x, D 1.09-1.24x.

## Notes

- See the path `facts-asked-again-after-each-edit` if several passes ask and change the tree in between.
- See the path `does-a-group-fit-on-the-line` if the fact is a width that decides where a printed line ends.
- See the path `value-of-a-graph-with-shared-parts` if several nodes can share a part, so that it is no tree.
- The entry in the map (C) or the field (D) must be cleared if the node or one below it changes or is freed.
- All versions call themselves for each level: very deep trees need a stack of their own.
