# Slots prepared for a kind

Problem: A pool hands out slots that must be prepared for the kind of the request, which is dear if the slot last served another kind.

Search words: affinity, warm, lru, connection pool

## Versions

- **A**: the slot that has been free the longest, whatever its kind
- **B** `wasmtime-031`: a free slot that last held the same kind; else the one of another kind that has waited longest, and a fresh slot only if none waits
- **C** `wasmtime-031`: the same, but a fresh slot is taken while no more than 20 used ones wait
- **D** `wasmtime-031`: the same with 100
- **E** `jemalloc-121`: the slot that was given back last, whatever its kind
- **F** `curl-071` + `wasmtime-031`: a free slot of the same kind, else a fresh one as long as there is any. Takes more memory.

## Go straight to

- size: one kind (fewest us for each request): **B** (`wasmtime-031`). Gain over A 1.00-2.3x, C 1.00x, D 1.00x, E 1.00x, F 1.00x.
- size: 20 kinds or more (fewest us for each request): **F** (`curl-071` + `wasmtime-031`). Gain over A 1.19-44x, B 1.01-24x, C 1.00-5.1x, D 1.00-1.83x, E 1.20-44x.
  - If memory is tight: **D** (`wasmtime-031`). Gain over A 1.19-44x, B 1.01-24x, C 1.00-5.1x, E 1.20-44x.

## Notes

- See the path `slots-cleaned-before-the-next-use` if every slot must be empty again before its next use.
- Nothing was timed: a model counted this. Assumed: 12 us to prepare a slot for another kind, 5 us more for a slot that was never used, 0.2 us for a slot that fits. The pool has 500 slots.
- The slots that wait prepared hold memory: with 2,000 kinds nearly all 500 in F, about a hundred in D, about ten in B, when few are in use.
- When almost all slots are in use, B, C, D and F hardly differ.
- The data of the last user must be removed from a slot also when the kind is the same.
- Not exactly the same result: within the choice of the slot.
