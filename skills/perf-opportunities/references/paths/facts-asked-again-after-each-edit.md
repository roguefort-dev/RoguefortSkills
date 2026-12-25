# Facts asked again after each edit

Problem: Several passes ask for a fact of every node of a tree; after each pass one node is replaced, and the nodes above it are made new.

Search words: intern, side table

## Versions

- **A**: a new map from address to fact for each pass
- **B** `postgresql-111`: one such map for all passes
- **C** `postgresql-111`: a field in each node keeps the fact; new nodes start with an empty field
- **D** `embree-016`: nothing is kept: each pass works out all facts in one walk from the leaves up

## Go straight to

- size: any; shape: chains and balanced trees: **C** (`postgresql-111`). Gain over A 2.6-6.4x, B 1.58-1.96x, D 1.31-1.57x.

## Notes

- See the path `facts-about-a-deep-tree` if one pass needs the fact once.
- See the path `does-a-group-fit-on-the-line` if the tree is a document to print and no longer changes.
- B and C are right only if a node never changes after it was made: an edit must make new nodes up to the root.
- In B the old trees must stay alive as long as the map, or a new node can get the address of an old one.
