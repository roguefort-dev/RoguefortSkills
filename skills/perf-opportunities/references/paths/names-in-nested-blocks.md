# Names in nested blocks

Problem: Keep the names of nested blocks, where an inner name hides an outer one until its block ends.

## Versions

- **A**: a new hash table for each block; a search goes from the inner table outwards
- **B** `redis-084`: the tables of ended blocks are emptied and used again
- **C** `redis-084`: the same, but a table that grew above 256 places is given back
- **D** `zstd-056`: one table for all; a list of the changes of a block, which are undone at its end
- **E**: one list for all blocks, searched from its end; a block ends by cutting the list
- **F** `wasmtime-006`: one table; an entry holds depth and generation of its block and is void when they no longer fit; hidden entries are kept aside

## Go straight to

- shape: blocks of about the same size: **D** (`zstd-056`). Gain over A 1.93-2.6x, B 1.44-2.1x, C 1.38-2.2x, E 1.00-1.09x, F 0.92-1.09x.
- shape: one huge block first, then many small ones: **F** (`wasmtime-006`). Gain over A 1.75x, B 1.53-1.56x, C 1.58-1.60x, D 1.47-1.50x.
- Anything else: **F** (`wasmtime-006`), the best over all measured cases without special needs.

## Notes

- See the path `nested-blocks-without-hidden-names` if no inner name ever hides an outer one.
- See the path `equal-values-in-nested-scopes` if the entries are values found equal, not names that hide each other.
- See the path `names-through-a-chain-of-scopes` if the scopes are finished and are only searched.
- Emptying a table costs time for its size, not for its entries: one huge block makes all later ones slow.
- The list is right for some dozen names in sight; with more, each search gets long.
- In the version with generations void entries stay in the table until their places are used again, and a generation number must not come round to an old value while entries with it are left.
