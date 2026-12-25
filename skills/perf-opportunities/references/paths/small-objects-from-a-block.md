# Small objects from a block

Problem: Make many small nodes of 16 to 64 bytes that are all given up together.

Search words: arena, bump allocator, free list, malloc, bulk free

## Versions

- **A**: each node comes from the general allocator and is freed on its own
- **B** `duckdb-079`: nodes are cut from the end of a block: two tests against the numbers in the header of the block, then the new end is stored there. Not if nodes must be given back one by one.
- **C** `duckdb-079`: the same with one subtraction whose sign tells if the node fits. Not if nodes must be given back one by one.
- **D** `duckdb-079` + `postgresql-169`: as in B, but both limits stand in the handle and not in the block. Not if nodes must be given back one by one.
- **E** `duckdb-079` + `postgresql-169`: limits in the handle and one test of the sign. Not if nodes must be given back one by one.
- **F** `duckdb-079`: nodes are cut from the start of the block upwards, with rounding, limits in the handle. Not if nodes must be given back one by one.

## Go straight to

- size: any: **F** (`duckdb-079`). Gain over A 11-17x, B 0.99-1.09x, C 1.01-1.07x, D 0.96-1.08x, E 0.97-1.04x.
  - If nodes must be given back one by one: **A**.

## Notes

- See the path `small-objects-from-threads` if several threads take the objects.
- See the path `unreachable-objects-of-a-compiler` if unreachable objects are to be removed before the end.
- See the path `found-values-kept-until-the-reply` if the objects are copies of values with any length, for one request.
- See the path `free-a-tree-of-many-objects` if the time to free the tree counts, or the caller must go on before all is freed.
- See the path `small-tree-nodes-in-a-pool` if nodes come and go one by one.
- The five ways to cut a block lie within a tenth of each other. A change from one to another is hardly worth the work.
- Blocks of 64 KB were kept for the next round. A node must be smaller than a block; larger ones need a way of their own.
- Things that must be closed or freed by code of their own do not belong into such a block.
