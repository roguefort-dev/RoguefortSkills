# Allocations picked for a profile

Problem: Tell for each place in a program how many objects and bytes it allocates, from all allocations or from a sample of them.

Search words: random number, malloc, heap profiler

## Versions

- **A**: every allocation is recorded, with its call stack
- **B**: each 64th allocation is recorded with the weight 64. Not if the bytes of each place have to come out right. Not if the allocations may repeat in a fixed pattern.
- **C** `jemalloc-026`: a counter of allocations is started at a random number (geometric distribution, 64 on average); at zero the allocation is recorded with the weight 64. Not if the bytes of each place have to come out right.
- **D** `golang-210`: a counter of bytes goes down by each size; below zero the allocation is recorded, with a weight of distance through size (at least 1). Not if the allocations may repeat in a fixed pattern.
- **E** `golang-211`: the distance in bytes is drawn from an exponential distribution, each recorded allocation counts once. Not if the bytes of each place have to come out right. Not if the number of objects of each place has to come out right.
- **F** `golang-211` + `golang-210`: the same distance; the weight is 1 divided by the chance that an allocation of this size is picked
- **G** `golang-211` + `golang-210`: the same, with the logarithm for the distance from a small table
- **H** `golang-210`: a random number for each allocation decides, by its size; the weight is 1 divided by the chance

## Go straight to

- size: any: **C** (`jemalloc-026`). Gain over A 50-51x, B 0.95-0.98x, D 1.71-1.76x, E 1.69-2.0x, F 1.72-2.1x, G 1.66-2.1x, H 1.09-1.48x.
  - If the bytes of each place have to come out right: **H** (`golang-210`). Gain over A 35-46x, D 1.19-1.56x, F 1.40-1.57x, G 1.39-1.52x.

## Notes

- E counts far too little for bytes and for objects, because its events have no weight: it only shows which places come first.
- C is right on average for bytes too, but a place with few large objects scatters widely.
- The gains are for recording that costs about 200 ns; the dearer the walk of the stack, the less the counting matters.
- The number of recorded allocations is about the same in all samples.
- Not exactly the same result: within the error of a sample; without the conditions named here the totals go wrong.
