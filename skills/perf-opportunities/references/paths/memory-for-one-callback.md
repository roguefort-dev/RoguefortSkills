# Memory for one callback

Problem: Give a callback a list of small entries (name and value) whose memory is needed only until it returns.

Search words: arena, scratch, free list, bump allocator

## Versions

- **A**: a block of a fixed size from the allocator for each entry, released after the call
- **B**: a block of the exact size from the allocator for each entry
- **C** `haproxy-059`: blocks of a fixed size from a list of free ones; the link stands in the free block. Not if an entry can be longer than a block (here 512 bytes).
- **D** `nginx-058`: an array of 128 fixed blocks, taken in order; one assignment sets the index back to zero. Not if an entry can be longer than a block (here 512 bytes). Not if the number of entries has no limit.
- **E** `duckdb-079` + `nginx-058`: exact sizes one behind the other in a chunk; the position is set back after the call
- **F** `simdjson-024`: one buffer that grows; entries are offsets until all are written, then addresses

## Go straight to

- size: any: **F** (`simdjson-024`). Gain over A 2.9-4.4x, B 2.9-6.9x, C 0.95-1.04x, D 0.91-1.00x, E 0.96-1.15x.

## Notes

- See the path `memory-of-many-results-back-soon` if the entries form a large result that is freed later.
- See the path `found-values-kept-until-the-reply` if the values must stay until the reply has been made.
- Nothing in this memory may be kept after the callback returns: what is needed later must be copied.
- In the growing buffer addresses are right only after the last entry was written, because the buffer may move.
- If the callback can start the same work again, set the index or the position back to its value before the call, not to zero.
