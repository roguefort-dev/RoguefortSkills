# Tree read in one order

Problem: Keep many trees in which each node has four children or none, build them once and walk them from front to back.

Search words: quadtree, breadth-first, implicit, rank, depth-first

## Versions

- **A**: each node is an object of its own with four pointers
- **B**: all nodes stand in one array; a node holds the numbers of its children
- **C** `simdjson-022`: the nodes stand in the order of the walk, and one bit says whether children follow; no pointers or numbers
- **D** `simdjson-022`: the same, and each node holds the place where its subtree ends
- **E** `simdjson-022`: the same as C, with the whole node packed in one 64-bit word
- **F** `simdjson-022`: C, walked in a loop without recursion
- **G** `simdjson-022`: D, walked in a loop without recursion
- **H** `simdjson-022`: E, walked in a loop without recursion
- **I** `box2d-001` + `simdjson-022`: C, read from the end to the front, so that the children come before their parent

## Go straight to

- use: memory counts (fewest bytes): **C** (`simdjson-022`). Gain over A 5.0x, B 3.0x, D 1.50x, E 1.00x.
- use: the time for building counts: **C** (`simdjson-022`). Gain over A 2.0-5.4x, B 1.45-2.3x, D 1.30-1.71x, E 1.02-1.16x.
- use: a walk over all nodes from front to back: **C** (`simdjson-022`). Gain over A 1.37-5.9x, B 1.09-1.70x, F 0.94-1.18x, G 0.97-1.50x, H 0.92-1.18x.
- use: values are added up from the leaves to the root: **I** (`box2d-001` + `simdjson-022`). Gain over A 2.0-7.0x, B 1.17-1.86x, C 1.16-1.56x.
- use: single leaves are looked for by their place: **B**. Gain over A 1.04-1.58x, C 1.47-27x, D 1.43-2.3x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.04-5.9x.

## Notes

- In C a subtree cannot be skipped without walking over it. D can skip, for four more bytes in each node.
- The objects of A were made one after the other, so they lay in the order of the walk. After many changes they would not.
- C to I cannot take a new node in the middle: build the tree anew.
- F to H find the place of a node by counting in curve order. That fits only squares that are cut into four equal parts, and a counter of 32 bits holds 16 levels.
- I needs a stack with three entries for each level: 64 entries are enough for 21 levels.
