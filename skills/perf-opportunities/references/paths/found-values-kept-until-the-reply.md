# Found values kept until the reply

Problem: Copy the values that a request with many keys has found, keep them until the reply is made, then free them.

Search words: arena, bump allocator, bulk free, free list, slab

## Versions

- **A**: a block of its own for each value
- **B** `redis-094`: 200 bytes in the request object, a block of its own for what does not fit
- **C** `sqlite-065`: 128 places of 128 bytes that belong to the connection, a block of its own for longer values
- **D** `duckstation-242`: one buffer that grows as values are added, with place and length of each
- **E** `duckdb-079`: chunks that double from 2 KB, freed together
- **F** `duckdb-063`: all values are found first, then one block of the exact size takes them
- **G** `duckdb-063`: one buffer and a list of ends, both kept for the next request. Takes more memory.

## Go straight to

- size: 1 to 5 values for each request: **G** (`duckdb-063`). Gain over A 4.1-6.7x, B 2.0-4.5x, C 2.0-4.4x, D 4.9-7.6x, E 2.6-10x, F 2.7-9.7x.
  - If memory is tight: **B** (`redis-094`). Gain over A 1.12-2.5x, C 0.91-1.38x, D 1.57-3.2x, E 0.73-2.2x, F 0.74-2.2x. Slower than E in "keep 5 values of 100 to 180 bytes" (compiled for plain x86-64), F in "keep 5 values of 100 to 180 bytes" (compiled for plain x86-64).
- size: 50 to 1,000 values for each request: **G** (`duckdb-063`). Gain over A 3.4-5.3x, B 3.4-5.3x, C 1.20-4.8x, D 2.4-8.0x, E 1.17-1.48x, F 0.95-1.42x.
  - If memory is tight: **F** (`duckdb-063`). Gain over A 2.7-5.2x, B 2.6-5.2x, C 0.87-4.7x, D 2.5-6.2x, E 0.97-1.24x. Slower than C in "keep 50 values of 8 to 40 bytes" (compiled for plain x86-64).
- Anything else: **F** (`duckdb-063`), the best over all measured cases without special needs. Gain over A 0.68-5.2x. Slower than A in "keep 1 values of 8 to 40 bytes" (compiled with AVX-512).

## Notes

- See the path `reply-with-its-length-in-front` for writing the reply.
- See the path `destination-that-lends-its-memory` if the values can be written straight to where they are needed.
- See the path `memory-for-one-callback` if the memory is needed only until a function returns.
- See the path `small-objects-from-a-block` if the objects are nodes of a few sizes that are made in large numbers.
- See the path `free-a-tree-of-many-objects` if the objects form a tree, and freeing it takes the time.
- F and G ask for all sizes before the first copy, so the values must stay where they are until then.
- The kept buffer of G stays as large as the largest request was: shrink it now and then.
- A buffer that grows moves its values: keep places and not addresses, as D, F and G do. The chunks of E never move.
