# Several buffers in one call

Problem: A function needs three buffers of known size in each call.

Search words: arena, scratch, single allocation

## Versions

- **A**: three blocks from the heap in each call
- **B** `sqlite-069`: one block from the heap in each call, cut into three
- **C** `sqlite-069` + `duckdb-078`: one block that is made before the loop, cut into three. Not if the callers cannot hand the memory in.

## Go straight to

- size: any: **C** (`sqlite-069` + `duckdb-078`). Gain over A 1.13-9.1x, B 0.95-8.2x.
  - If the callers cannot hand the memory in: **B** (`sqlite-069`). Gain over A 1.04-2.4x.

## Notes

- See the path `short-scratch-in-each-call` if one buffer is enough.
- Each part must begin at a multiple of what its type needs.
- Writes past the end of one part fall into the next one, where tools that watch the heap do not see them.
- With large blocks the times of A and B differ between runs, as the heap gives blocks back to the system or keeps them.
