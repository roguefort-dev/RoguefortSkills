# Sort keys that begin alike

Problem: Sort a block of texts that may all begin with the same bytes.

Search words: common prefix, cached prefix, multikey quicksort, sst

## Versions

- **A**: places and lengths are sorted; every comparison reads both whole keys
- **B** `victoriametrics-001`: the comparison leaves out the shared start
- **C** `pebble-047`: the first 8 bytes as a big-endian number are sorted together with the place; the text is read only if the numbers are equal
- **D** `victoriametrics-001` + `pebble-047`: the same with the 8 bytes behind the shared start

## Go straight to

- shape: the keys share no start: **C** (`pebble-047`). Gain over A 2.1-2.7x, B 2.3-2.9x, D 0.97-0.99x.
- shape: all keys share a start of 8 bytes or more: **D** (`victoriametrics-001` + `pebble-047`). Gain over A 2.3-3.3x, B 2.3-2.9x, C 2.9-3.8x.
- Anything else: **D** (`victoriametrics-001` + `pebble-047`), the best over all measured cases without special needs. Gain over A 2.2-3.3x.

## Notes

- See the path `keys-that-begin-alike` if a key is searched in a block that is sorted already.
- See the path `sort-values-of-any-type` if the values can have several types.
- B and D need a start that all keys share, and its length. C and D use 16 bytes more for each key while they sort.
- Not exactly the same result: within the order of equal keys.
