# List in an arena of unknown length

Problem: Read a list whose length is not known before into an arena, where memory is never given back one by one.

Search words: realloc, chunked, scratch

## Versions

- **A**: the list grows in the arena by doubling; if something else was taken from the arena in between, the old copy stays behind
- **B** `rocksdb-073`: the first 8 items are kept on the stack; a longer list goes on in the arena
- **C** `rocksdb-073`: the same with 32 items on the stack
- **D** `simdjson-014`: the items are counted by skipping over them, then read into a list of the right size. Not if the input can be read only once.
- **E** `redis-084`: one growing list is kept for all calls; the finished items are copied into the arena

## Go straight to

- size: lists of up to about 3 items: **A**. Gain over B 1.02-1.15x, C 1.03-1.26x, D 0.90-1.00x, E 0.99-1.12x.
- size: lists of up to about 20 items, or some very long ones: **E** (`redis-084`). Gain over A 1.03-1.26x, B 0.97-1.07x, C 1.07-1.23x, D 1.11-1.24x.
- use: the memory of the arena counts (fewest words per item): **E** (`redis-084`). Gain over A 1.40-2.0x, B 1.00-1.67x, C 1.00-1.65x, D 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If the items can hold lists themselves, the list of E must be used like a stack.
