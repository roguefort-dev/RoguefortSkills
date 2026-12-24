# Absent keys and table fill

Problem: Look up fixed-size keys in an open-addressing hash table when many of the keys are not in it.

## Versions

- **A**: slots probed one after the other, table doubles only when 7/8 full
- **B** `velox-002`: the same probing, but the table doubles at about 70% full. Takes more memory.
- **C** `velox-002`: the same probing, never more than half full. Takes more memory.
- **D** `clickhouse-065`: entries kept in the order of their hash, so a miss stops early; still 7/8 full
- **E** `abseil-081`: a byte of the hash for each slot, compared 8 or 16 at a time; up to 7/8 full
- **F** `abseil-081` + `velox-002`: the same bytes, and the table doubles at about 70% full. Takes more memory.

## Go straight to

- size: table fits the caches (up to about 65,000 keys): **F** (`abseil-081` + `velox-002`). Gain over A 1.18-12x, B 1.07-3.9x, C 0.94-3.9x, D 1.12-5.4x, E 0.99-7.5x.
  - If memory is tight: **E** (`abseil-081`). Gain over A 1.14-3.4x, D 0.73-3.3x. Slower than D in "0.86 of 2^10 keys, 100% absent" (compiled with AVX-512).
- size: table far larger than the caches; hits: half or more of the keys absent: **F** (`abseil-081` + `velox-002`). Gain over A 2.4-8.9x, B 1.06-3.5x, C 0.89-1.78x, D 1.61-5.0x, E 0.99-2.3x. Slower than C in "0.60 of 2^22 keys, 50% absent" (compiled for plain x86-64).
  - If memory is tight: **E** (`abseil-081`). Gain over A 2.4-5.7x, D 1.62-2.6x.
- size: table far larger than the caches; hits: nearly all keys present: **C** (`velox-002`). Gain over A 1.66-3.0x, B 1.03-1.73x, D 1.48-5.3x, E 1.70-2.0x, F 1.63-1.98x. The byte array costs a second cache miss for each hit.
  - If memory is tight: **E** (`abseil-081`). Gain over A 0.82-1.68x, D 0.78-2.9x. Slower than A in "0.60 of 2^22 keys, 0% absent" (compiled with AVX-512), D in "0.60 of 2^22 keys, 0% absent" (compiled with AVX-512).
- Anything else: **E** (`abseil-081`), the best over all measured cases without special needs.

## Notes

- See the path `short-text-keys-in-a-table` if the keys are texts.
- See the path `keys-of-a-table-that-is-filled-once` if the table never grows and its size is given.
- See the path `hash-table-nearly-full` if the table must be nearly full because memory is short.
- See the path `hash-table-churn-deletions` if entries are also deleted all the time.
- What counts is how full the table really is: a table that doubles at 7/8 may be less than half full for the number of keys at hand, and then only the byte array gains.
- Doubling earlier takes up to twice the memory for each key.
- One value marks an empty slot: a real key with that value needs a place of its own.
