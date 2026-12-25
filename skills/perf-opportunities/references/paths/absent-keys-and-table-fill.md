# Absent keys and table fill

Problem: Look up fixed-size keys in an open-addressing hash table when many of the keys are not in it.

Search words: open addressing, load factor, control bytes, swiss table

## Versions

- **A**: slots probed one after the other, table doubles only when 7/8 full
- **B** `velox-002`: the same probing, but the table doubles at about 70% full. Takes more memory.
- **C** `velox-002`: the same probing, never more than half full. Takes more memory.
- **D** `clickhouse-065`: entries kept in the order of their hash, so a miss stops early; still 7/8 full
- **E** `abseil-081`: a byte of the hash for each slot, compared 8 or 16 at a time; up to 7/8 full
- **F** `abseil-081` + `velox-002`: the same bytes, and the table doubles at about 70% full. Takes more memory.

## Go straight to

- size: table fits the caches (up to about 65,000 keys): **F** (`abseil-081` + `velox-002`). Gain over A 1.19-13x, B 1.07-4.3x, C 0.95-4.1x, D 1.13-6.0x, E 1.00-7.4x.
  - If memory is tight: **E** (`abseil-081`). Gain over A 1.15-4.3x, D 0.75-3.4x. Slower than D in "0.86 of 2^10 keys, 100% absent" (compiled with AVX-512).
- size: table far larger than the caches; hits: half or more of the keys absent: **F** (`abseil-081` + `velox-002`). Gain over A 2.3-9.0x, B 1.12-5.2x, C 0.92-1.87x, D 1.64-5.1x, E 1.00-2.1x.
  - If memory is tight: **E** (`abseil-081`). Gain over A 2.3-5.1x, D 1.64-2.9x.
- size: table far larger than the caches; hits: nearly all keys present: **C** (`velox-002`). Gain over A 1.65-2.9x, B 1.02-1.70x, D 1.48-5.2x, E 1.64-1.90x, F 1.56-1.89x. The byte array costs a second cache miss for each hit.
  - If memory is tight: **E** (`abseil-081`). Gain over A 0.87-1.76x, D 0.82-2.9x. Slower than A in "0.60 of 2^22 keys, 0% absent" (compiled with AVX-512), D in "0.60 of 2^22 keys, 0% absent" (compiled with AVX-512).
- Anything else: **E** (`abseil-081`), the best over all measured cases without special needs. Gain over A 0.87-5.1x. Slower than A in "0.60 of 2^22 keys, 0% absent" (compiled with AVX-512).

## Notes

- See the path `short-text-keys-in-a-table` if the keys are texts.
- See the path `keys-of-a-table-that-is-filled-once` if the table never grows and its size is given.
- See the path `hash-table-nearly-full` if the table must be nearly full because memory is short.
- See the path `hash-table-churn-deletions` if entries are also deleted all the time.
- What counts is how full the table really is: a table that doubles at 7/8 may be less than half full for the number of keys at hand, and then only the byte array gains.
- Doubling earlier takes up to twice the memory for each key.
- One value marks an empty slot: a real key with that value needs a place of its own.
