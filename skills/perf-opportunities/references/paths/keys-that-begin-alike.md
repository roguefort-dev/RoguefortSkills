# Keys that begin alike

Problem: Find the first key that is not below a wanted one in a sorted block of texts that may all begin with the same bytes.

Search words: prefix compression, byte swap, common prefix, b-tree

## Versions

- **A**: a binary search; every step compares the whole keys from their first byte with the compare of the library
- **B** `victoriametrics-001`: the shared start is compared once with the wanted key; every step compares only what follows it
- **C** `libdeflate-007`: every step leaves out the bytes that are known to be equal to the nearest smaller and the nearest larger key seen so far
- **D** `zstd-084`: whole keys, compared in words of 8 bytes; the trailing zeros of the XOR give the first different byte
- **E** `pebble-047`: the first 8 bytes of each key stand side by side as big-endian numbers; the text is read only if they are equal
- **F** `victoriametrics-001` + `pebble-047`: the shared start is compared once, and the numbers hold the 8 bytes behind it

## Go straight to

- shape: the keys share no start: **E** (`pebble-047`). Gain over A 1.56-1.66x, B 1.60-1.78x, C 1.49-2.3x, D 1.31-2.7x, F 1.04-1.10x.
- shape: all keys share a start of 8 bytes or more: **F** (`victoriametrics-001` + `pebble-047`). Gain over A 1.58-2.1x, B 1.52-1.93x, C 1.48-2.9x, D 1.36-3.5x, E 1.53-2.1x.
- Anything else: **F** (`victoriametrics-001` + `pebble-047`), the best over all measured cases without special needs. Gain over A 1.44-2.1x.

## Notes

- See the path `sort-keys-that-begin-alike` if the keys must be sorted, not searched.
- See the path `exact-key-in-sorted-texts` if only an exact match counts.
- See the path `separators-of-a-tree-node` if the block is a tree node of at most 64 texts that rarely changes.
- B and F need the length of the shared start, stored with the block. A wanted key that is shorter than the start or differs inside it is answered before the search.
- E and F store 8 more bytes for each key.
