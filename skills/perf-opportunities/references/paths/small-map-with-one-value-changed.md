# Small map with one value changed

Problem: Make a new version of a map that is never changed, in which one key that it already has gets another value; older versions stay readable.

Search words: hamt, persistent, copy-on-write, trie, structural sharing

## Versions

- **A**: a new table is filled with all entries, each hashed again
- **B** `hashbrown-006`: the table is copied as memory, then the one value is changed. Not if an entry has to be copied by its own code.
- **C** `dotnet-176`: index and keys are shared by all versions; only the array of values is copied
- **D** `dotnet-176` + `pebble-003`: index and keys are shared; the values lie in blocks of 32, one block and the list of blocks are copied
- **E** `pebble-003`: a balanced search tree; only the nodes on the path to the key are copied. Not if the keys have no order, or readers can only use a hash map.

## Go straight to

- size: up to about 50 entries: **C** (`dotnet-176`). Gain over A 0.91-7.1x, B 0.91-2.4x, D 1.08-2.8x, E 1.86-4.8x.
- size: about 1,000 entries with values of 8 bytes: **C** (`dotnet-176`). Gain over A 3.4-29x, B 1.64-8.3x, D 1.06-1.36x, E 2.7-4.0x.
- size: about 1,000 entries with values of 64 bytes: **D** (`dotnet-176` + `pebble-003`). Gain over A 4.9-37x, B 3.0-13x, C 1.58-4.5x, E 1.65-3.6x.
- size: about 50,000 entries; use: hardly a look-up between two changes: **E** (`pebble-003`). Gain over A 834-1336x, B 663-1545x, C 6.4-501x, D 5.7-7.9x.
  - If the keys have no order, or readers can only use a hash map: **D** (`dotnet-176` + `pebble-003`). Gain over A 108-224x, B 84-259x, C 0.81-87x. Slower than C in "50000 entries, values of 8 bytes, 0 look-ups" (compiled with AVX-512).
- size: about 50,000 entries; use: 100 look-ups or more between two changes: **D** (`dotnet-176` + `pebble-003`). Gain over A 71-127x, B 55-152x, C 0.86-44x, E 1.58-3.3x. Slower than C in "50000 entries, values of 8 bytes, 100 look-ups" (compiled with AVX-512).
- size: about 1,000 entries or more; use: the memory made new for each change counts (fewest bytes): **E** (`pebble-003`). Gain over A 130-6863x, B 130-6863x, C 16-1905x, D 1.02-15x.
  - If the keys have no order, or readers can only use a hash map: **D** (`dotnet-176` + `pebble-003`). Gain over A 78-792x, B 78-792x, C 16-220x.
- Anything else: **D** (`dotnet-176` + `pebble-003`), the best over all measured cases without special needs. Gain over A 0.81-224x. Slower than A in "6 entries, values of 64 bytes, 0 look-ups" (compiled for plain x86-64).

## Notes

- See the path `copy-of-a-whole-hash-table` if the copy is changed in many places afterwards.
- C and D share the index only while the set of keys stays the same: a new or a removed key needs a new index.
- The old versions share parts with the new one: free a part only when no version uses it any more (counted references or a garbage collector).
- Not exactly the same result: within the order in which a walk over all entries meets them.
