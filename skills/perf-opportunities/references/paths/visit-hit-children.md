# Visit hit children

Problem: A node test gives a mask of hit children and their distances; visit the nearest first.

Search words: ray tracing, sorting network, octant, traversal order

## Versions

- **A**: the hits listed and sorted, then pushed
- **B** `dav1d-004`: the hits listed with an insertion sort
- **C** `embree-028`: a loop over the set bits, short paths for one and two hits
- **D** `embree-028` + `kfr-021`: the same, a sorting network for three and four hits
- **E** `embree-044`: all lanes sorted with the lane number in the low bits of the key. Not if children at almost the same distance must keep their exact order.
- **F** `embree-028` + `embree-044`: short paths for one and two hits, else all lanes sorted. Not if children at almost the same distance must keep their exact order.
- **G** `jolt-045`: hit lanes shifted to the front

## Go straight to

- size: 4 children, hundreds of nodes visited again and again, or 0 to 2 hits, or all 4 hit at nearly every node: **F** (`embree-028` + `embree-044`). Gain over A 7.1-35x, B 1.04-5.6x, C 1.01-6.2x, D 1.01-3.8x, E 0.88-4.1x, G 1.22-5.6x. Slower than E in "4 children, 0 to 2 hits, 100000 nodes" (compiled with AVX-512).
  - If children at almost the same distance must keep their exact order: **B** (`dav1d-004`). Gain over A 2.8-25x, C 0.75-1.29x, D 0.67-1.28x, G 0.76-3.3x. Slower than C in "4 children, 0 to 2 hits, 500 nodes" (compiled for plain x86-64), D in "4 children, all hit, 100000 nodes" (compiled for plain x86-64), G in "4 children, all hit, 500 nodes" (compiled for plain x86-64).
- size: 4 children, many different nodes; hits: any number that changes from node to node, also 3 and 4 in turn: **E** (`embree-044`). Gain over A 9.5-14x, B 2.3-4.6x, C 2.5-5.1x, D 1.90-3.0x, F 0.88-1.67x, G 2.6-4.8x. Slower than F in "4 children, 3 or more hits, 100000 nodes" (compiled with AVX-512).
  - If children at almost the same distance must keep their exact order: **D** (`embree-028` + `kfr-021`). Gain over A 4.4-5.4x, B 1.23-1.57x, C 1.30-1.71x, G 1.39-1.63x.
- size: 8 children, many different nodes: **F** (`embree-028` + `embree-044`). Gain over A 3.0-7.9x, B 1.01-1.95x, C 0.98-2.0x, D 1.01-1.98x, E 0.96-4.0x, G 1.34-3.3x.
  - If children at almost the same distance must keep their exact order: **B** (`dav1d-004`). Gain over A 2.0-7.8x, C 0.95-1.06x, D 0.95-1.03x, G 0.82-3.3x. Slower than G in "8 children, all hit, 100000 nodes" (compiled for plain x86-64).
- size: 8 children, hundreds of nodes visited again and again: **C** (`embree-028`). Gain over A 3.4-30x, B 0.85-1.65x, D 0.92-1.10x, E 1.38-20x, F 0.88-2.6x, G 1.03-15x. Slower than B in "8 children, all hit, 500 nodes" (compiled with AVX-512), F in "8 children, 0 to 2 hits, 500 nodes" (compiled for plain x86-64).
- Anything else: **B** (`dav1d-004`), the best over all measured cases without special needs. Gain over A 2.0-29x.

## Notes

- See the path `sort-few-small-items` if a few items are only to be sorted.
- See the path `short-lists-by-falling-score` if a list of scores is to be sorted completely.
- B to G compare the bits of the distances: they must not be negative, -0 or NaN.
- E and F write a place for every child: leave room for all of them on the stack.
- Not exactly the same result: within ties: children at almost the same distance may change places.
