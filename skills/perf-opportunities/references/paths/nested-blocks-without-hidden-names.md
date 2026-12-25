# Nested blocks without hidden names

Problem: Keep the names of nested blocks, where an inner block never repeats a name of an outer one.

Search words: scope, symbol table, arena, undo

## Versions

- **A**: a new hash table for each block; a search goes from the inner table outwards
- **B**: one table; at the end of a block its names are removed one by one
- **C** `redis-084`: a table for each block; the tables of ended blocks are emptied and used again
- **D** `zstd-056`: one table for all; a list of the changes of a block, which are undone at its end
- **E** `wasmtime-006`: one table; an entry holds depth and generation of its block; the end of a block raises the generation, and its entries are void

## Go straight to

- size: any: **E** (`wasmtime-006`). Gain over A 2.4-3.1x, B 1.14-1.30x, C 1.58-1.70x, D 1.13-1.27x.

## Notes

- See the path `names-in-nested-blocks` if an inner name can hide an outer one.
- See the path `equal-values-in-nested-scopes` if the entries are values found equal, not names.
- Without a removal, void entries stay in the table until their places are used again: it can grow larger than the names in sight.
- The generation number must not come round to an old value while entries with it are left.
