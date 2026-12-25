# Chain with the last found in front

Problem: Find names in a finished hash table with chains.

Search words: symbol, hash chain, bucket

## Versions

- **A**: 8,192 buckets, whatever the number of names
- **B** `varnish-018`: the same; a node that was found moves to the front of its chain
- **C** `abseil-003`: the number of buckets grew with the names
- **D** `abseil-003` + `varnish-018`: a table that grew, and the node that was found moves to the front
- **E**: 64 buckets, whatever the number of names
- **F** `varnish-018`: 64 buckets, and the node that was found moves to the front

## Go straight to

- size: up to about a thousand names: **A**. Gain over B 0.93-1.04x, C 1.00-1.15x, D 0.98-1.17x, E 1.02-2.1x, F 1.10-3.3x.
- size: about 100,000 names; order: a few names are wanted often: **D** (`abseil-003` + `varnish-018`). Gain over A 3.6-3.7x, B 1.81-1.84x, C 1.13-1.15x.
- size: about 100,000 names; order: all names in turn, or the same 2,000 names in turn: **C** (`abseil-003`). Gain over A 3.1-3.8x, B 0.97-5.0x, D 0.95-1.18x.
- Anything else: **C** (`abseil-003`), the best over all measured cases without special needs. Gain over A 0.87-3.8x. Slower than A in "1000 names, find, a few names often" (compiled with AVX-512).

## Notes

- See the path `names-gathered-in-a-chained-table` if the table is filled again and again.
- Moving a node writes to the table during a search: several threads may then no longer search at the same time without a lock.
- Short chains need no such move. First give the table enough buckets.
- If all names of a large table are asked in turn, the move makes the search slower: the name asked next is the one that was moved longest ago. If always the same few are asked, it shortens long chains as well as more buckets do.
- Only names that are in the table were looked up. A search for a missing name goes through its whole chain, so there only more buckets help.
- Not exactly the same result: within the order of the names in a chain.
