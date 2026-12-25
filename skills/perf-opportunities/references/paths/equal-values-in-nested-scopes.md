# Equal values in nested scopes

Problem: Find for each item an equal one that stands earlier in the same scope or in a scope around it.

Search words: scoped hash table, dominator, value numbering

## Versions

- **A**: each scope gets a copy of the table of its parent, filled entry by entry
- **B** `hashbrown-006`: the arrays of the parent's table are copied as blocks
- **C** `zstd-056`: one table; a list of the changes of each scope, which are undone at its end
- **D** `wasmtime-006`: one table; an entry holds its depth and a generation number, and counts while that depth still has the same number
- **E** `mesa-005`: one table; an entry holds the first and last number of the scopes inside its own, and counts if the present scope lies between them

## Go straight to

- size: any: **E** (`mesa-005`). Gain over A 2.1-22x, B 1.08-8.6x, C 0.89-2.9x, D 0.99-1.47x. Slower than C in "5000 items, about 40 in a scope, flat" (compiled with AVX-512).

## Notes

- See the path `write-that-reaches-a-read` if a read needs the last write of its variable in the blocks above it.
- See the path `names-in-nested-blocks` if an inner entry hides an outer one of the same name.
- See the path `nested-blocks-without-hidden-names` if names are declared in blocks and looked up later.
- C, D and E need the scopes to be walked one after the other, each one with all scopes inside it before the next.
- E needs scopes that are numbered in the order of the walk, with the last number inside each scope known before.
