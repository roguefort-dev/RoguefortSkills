# Totals by a short key

Problem: Add up values by a key of 2 or 4 bytes.

Search words: direct array, group by, aggregation, hash table

## Versions

- **A**: a general table: keys as bytes on the heap, hash over bytes
- **B** `questdb-068`: key and sum side by side in the slot, key 0 means empty and the real key 0 has a place of its own
- **C** `questdb-068` + `abseil-081`: the same with a tag byte for each slot
- **D** `clickhouse-064`: keys and sums in two arrays, the sum in the slot itself
- **E** `duckdb-001`: an array addressed by the key

## Go straight to

- size: keys of 16 bits: **E** (`duckdb-001`). Gain over A 3.6-12x, B 1.59-5.7x, C 2.5-7.0x, D 2.2-6.1x.
- size: keys of 32 bits: **B** (`questdb-068`). Gain over A 2.2-6.0x, C 1.21-2.8x, D 0.83-1.14x. Slower than D in "4000000 rows, 10 keys of 32 bits" (compiled with AVX-512).
- Anything else: **B** (`questdb-068`), the best over all measured cases without special needs. Gain over A 1.36-6.0x.

## Notes

- See the path `sum-per-small-code` if the keys are numbers given out one after the other, such as codes of a dictionary or numbers of groups, with a known limit; here a key is a raw value that can be anything its 2 or 4 bytes can hold.
- See the path `map-from-small-codes` if values are only stored and read, not added up.
- See the path `most-common-value-of-a-column` if only the most frequent key is wanted.
- With an array, a key with the sum 0 looks like a missing key; keep a bit for each key if that matters.
- D marks an empty slot with a number that no 32-bit key can be; keys of 8 bytes need another mark.
- Not exactly the same result: within the order in which the keys come out.
