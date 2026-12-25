# Free a tree of many objects

Problem: Build a tree of many nodes of one size and free it as a whole.

Search words: arena, bump allocator, bulk free, allocator

## Versions

- **A**: each node from the general allocator; the tree is visited and each node is freed
- **B**: the same, but all nodes come from a heap of their own
- **C**: the heap of its own is destroyed as a whole. Not if a node owns something that must be released by itself, such as a file, or can outlive the tree.
- **D** `duckdb-079`: the nodes are cut from chunks that grow up to 1 MB; only the chunks are freed. Not if single nodes are freed while the tree is still used. Not if a node owns something that must be released by itself, such as a file, or can outlive the tree.
- **E** `sqlite-079`: the nodes are cut from chunks of 64 nodes; only the chunks are freed. Not if single nodes are freed while the tree is still used. Not if a node owns something that must be released by itself, such as a file, or can outlive the tree.
- **F** `redis-141`: the tree is unlinked, and another thread visits and frees the nodes. Needs several free threads.
- **G**: the tree is unlinked, and 256 nodes are freed in each later step

## Go straight to

- use: the time to build counts: **D** (`duckdb-079`). Gain over A 1.62-2.5x, B 1.63-3.7x, C 1.67-3.7x, E 1.02-1.14x, F 1.62-2.6x, G 1.62-2.6x.
  - If single nodes are freed while the tree is still used: **A**. Gain over B 0.87-1.71x, C 0.96-1.71x, F 0.92-1.15x, G 0.95-1.16x. Slower than B in "1000000 nodes, build" (compiled for plain x86-64).
- size: about 1,000 nodes; use: the time until all is free counts: **E** (`sqlite-079`). Gain over A 46-49x, B 80-83x, C 33x, D 10-13x, F 159-166x, G 45-48x.
  - If single nodes are freed while the tree is still used: **C**. Gain over A 1.41-1.48x, B 2.4-2.5x, F 4.8-5.0x, G 1.38-1.44x.
    - If a node owns something that must be released by itself, such as a file, or can outlive the tree: **A**. Gain over B 1.68-1.73x, F 3.4x, G 0.98x.
- size: 50,000 nodes or more; use: the time until all is free counts: **D** (`duckdb-079`). Gain over A 35-50x, B 36-52x, C 2.1-3.5x, E 2.2-3.5x, F 39-55x, G 33-45x.
  - If single nodes are freed while the tree is still used: **C**. Gain over A 11-24x, B 11-25x, F 12-26x, G 10-22x.
    - If a node owns something that must be released by itself, such as a file, or can outlive the tree:
      - Compiled for plain x86-64: **A**. Gain over B 1.00-1.02x, F 1.11-1.12x, G 0.92-0.96x.
      - Compiled with AVX-512 allowed: **G**. Gain over A 1.07-1.20x, B 1.11-1.23x, F 1.14-1.20x.
- use: the caller has to go on soon: **G**. Gain over A 488-33825x, B 828-34835x, C 334-1395x, D 104-674x, E 10-1483x, F 15-386x.
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 0.86-33825x. Slower than A in "1000 nodes, build" (compiled for plain x86-64).

## Notes

- See the path `found-values-kept-until-the-reply` if the objects are a flat list of values for one request.
- See the path `small-objects-from-a-block` if the time to make the nodes counts, and all of them go together.
- In G the rest of the work is done later by the same thread. The steps must really be called, or the memory is never freed.
