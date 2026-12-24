# Visit hit children

Problem: A node test gives a mask of hit children and their distances; visit the nearest first.

## Versions

- **A**: the hits listed and sorted, then pushed
- **B** `dav1d-004`: the hits listed with an insertion sort
- **C** `embree-028`: a loop over the set bits, short paths for one and two hits
- **D** `embree-028` + `kfr-021`: the same, a sorting network for three and four hits
- **E** `embree-044`: all lanes sorted with the lane number in the low bits of the key. Not if children at almost the same distance must keep their exact order.
- **F** `embree-028` + `embree-044`: short paths for one and two hits, else all lanes sorted. Not if children at almost the same distance must keep their exact order.
- **G** `jolt-045`: hit lanes shifted to the front

## Go straight to

- size: 4 children, hundreds of nodes visited again and again, or 0 to 2 hits, or all hit: **F** (`embree-028` + `embree-044`). Gain over A 7.3-35x, B 1.02-5.5x, C 1.00-6.1x, D 0.98-3.8x, E 0.88-4.0x, G 1.27-5.7x. Slower than E in "4 children, 0 to 2 hits, 100000 nodes" (compiled with AVX-512).
  - If children at almost the same distance must keep their exact order: **B** (`dav1d-004`). Gain over A 3.0-26x, C 0.73-1.30x, D 0.69-1.33x, G 0.79-3.3x. Slower than C in "4 children, 0 to 2 hits, 500 nodes" (compiled for plain x86-64), D in "4 children, all hit, 100000 nodes" (compiled with AVX-512), G in "4 children, all hit, 500 nodes" (compiled for plain x86-64).
- size: 4 children, many different nodes; hits: any number, hard to predict: **E** (`embree-044`). Gain over A 9.9-15x, B 2.3-4.6x, C 2.4-5.0x, D 1.88-2.9x, F 0.88-1.67x, G 2.7-4.7x. Slower than F in "4 children, 3 or more hits, 100000 nodes" (compiled with AVX-512).
  - If children at almost the same distance must keep their exact order: **D** (`embree-028` + `kfr-021`). Gain over A 4.6-5.6x, B 1.22-1.57x, C 1.29-1.72x, G 1.40-1.62x.
- size: 8 children, many different nodes: **F** (`embree-028` + `embree-044`). Gain over A 3.0-7.2x, B 1.00-2.0x, C 0.96-2.1x, D 1.00-2.0x, E 0.99-3.9x, G 1.37-3.2x.
  - If children at almost the same distance must keep their exact order: **B** (`dav1d-004`). Gain over A 2.0-7.2x, C 0.94-1.07x, D 0.95-1.04x, G 0.82-3.2x. Slower than G in "8 children, all hit, 100000 nodes" (compiled for plain x86-64).
- size: 8 children, hundreds of nodes visited again and again: **C** (`embree-028`). Gain over A 3.4-29x, B 0.87-1.64x, D 0.92-1.09x, E 1.37-20x, F 0.88-2.5x, G 1.16-14x. Slower than B in "8 children, any number of hits, 500 nodes" (compiled with AVX-512), F in "8 children, 0 to 2 hits, 500 nodes" (compiled for plain x86-64).
- Anything else: **B** (`dav1d-004`), the best over all measured cases without special needs.

## Notes

- B to G compare the bits of the distances: they must not be negative, -0 or NaN.
- E and F write a place for every child: leave room for all of them on the stack.
- Not exactly the same result: within ties: children at almost the same distance may change places.
