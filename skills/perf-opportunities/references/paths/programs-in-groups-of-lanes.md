# Programs in groups of lanes

Problem: Run many items, each with one of 64 programs, in an order that you can choose.

Search words: sort by shader, wavefront, coherence, bucket, simt

## Versions

- **A**: the items run in the order of arrival
- **B** `melonds-135`: a counting sort by program over all items
- **C** `cycles-091`: the list is cut into chunks of 1,024 items, and each chunk is sorted by program
- **D** `cycles-091`: the same with chunks of 8,192 items
- **E** `embree-081`: a small bucket for each program; a bucket is run as soon as it holds 32 items, the rest at the end. Not if items may not wait until 32 of their kind have come.

## Go straight to

- use: groups of 32 lanes that run every program one of their lanes needs; order: neighbours often need the same program (fewest units per item in all): **D** (`cycles-091`). Gain over A 1.10x, B 1.47x, C 1.05x, E 1.03x.
- use: groups of 32 lanes that run every program one of their lanes needs; order: neighbours need different programs (fewest units per item in all): **D** (`cycles-091`). Gain over A 3.8x, B 12x, C 1.29x, E 1.41x.
- use: one item after the other on a processor, by a call through a pointer; order: neighbours often need the same program: **A**. Gain over B 1.05-1.06x, C 1.06-1.07x, D 1.05-1.06x, E 1.06x.
- use: one item after the other on a processor, by a call through a pointer; order: neighbours need different programs: **D** (`cycles-091`). Gain over A 1.17-1.19x, B 1.04x, C 1.01-1.02x, E 1.02-1.04x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `cells-and-repetitions-in-groups-of-lanes` if the items form a grid and the program depends on one axis.
- See the path `paths-through-stages-in-lane-groups` if each item goes through several kinds of work, one after the other.
- The cases with lanes were counted in a model, not timed. Assumed: a program takes 10 to 200 units, 2,048 lines of 32 items stay in the cache, any other line costs 20 units. Chunks of 8,192 items just fit this cache; choose the chunk for your own.
- A sort over all items puts items side by side whose data lie far apart. That is what makes B expensive if neighbours are not alike.
- To make the order, count and scatter. A general sort took several times as long.
- Not exactly the same result: within the order in which the items run, so they must not depend on each other.
