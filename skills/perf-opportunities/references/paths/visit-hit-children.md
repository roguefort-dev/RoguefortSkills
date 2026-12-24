# Visit hit children

Problem: A node test gives a mask of hit children and their distances; visit the nearest first.

## Versions

- **A**: the hits listed and sorted, then pushed
- **B** `dav1d-004`: the hits listed with an insertion sort
- **C** `embree-028`: a loop over the set bits, short paths for one and two hits
- **D** `embree-028` + `kfr-021`: the same, a sorting network for three and four hits
- **E** `embree-044`: all lanes sorted with the lane number in the low bits of the key
- **F** `embree-028` + `embree-044`: short paths for one and two hits, else all lanes sorted
- **G** `jolt-045`: hit lanes shifted to the front

## Go straight to

- 4 children: **F** (`embree-028` + `embree-044`). Faster than A 9.7-35x, B 1.15-5.5x, C 1.13-6.1x, D 1.21-3.8x, E 0.95-4.0x, G 1.27-5.7x.
- 4 children, many nodes, hits hard to predict: **E** (`embree-044`). Faster than A 9.9-15x, B 2.3-4.6x, C 2.4-5.0x, D 1.88-2.9x, F 0.88-1.67x, G 2.7-4.7x. Slower in some cases than F (most in "4 children, 3 or more hits, 100000 nodes", all instructions).
- 8 children, tree larger than the branch predictor can learn: **F** (`embree-028` + `embree-044`). Faster than A 3.0-7.2x, B 1.0-2.0x, C 0.96-2.1x, D 1.0-2.0x, E 0.99-3.9x, G 1.37-3.2x.
- 8 children, few nodes visited again and again: **C** (`embree-028`). Faster than A 3.4-29x, B 0.87-1.64x, D 0.92-1.09x, E 1.37-20x, F 0.88-2.5x, G 1.16-14x. Slower in some cases than B (most in "8 children, any number of hits, 500 nodes", all instructions), F (most in "8 children, 0 to 2 hits, 500 nodes", plain x86-64).
