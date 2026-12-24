# Totals by a short key

Problem: Add up values by a key of 2, 4 or 8 bytes.

## Versions

- **A**: a general table: keys as bytes on the heap, hash over bytes
- **B** `questdb-068`: key and sum side by side in the slot, key 0 means empty
- **C** `questdb-068` + `abseil-081`: the same with a tag byte for each slot
- **D** `clickhouse-064`: keys and sums in two arrays, the sum in the slot itself
- **E** `duckdb-001`: an array addressed by the key

## Go straight to

- keys of 16 bits: **E** (`duckdb-001`). Faster than A 3.5-10x, B 1.61-5.6x, C 2.3-7.0x, D 2.1-5.9x.
- keys of 32 bits: **B** (`questdb-068`). Faster than A 2.3-5.9x, C 1.26-2.8x, D 0.83-1.2x. Slower in some cases than D (most in "4000000 rows, 10 keys of 32 bits", all instructions).

## Notes

- With an array, a key with the sum 0 looks like a missing key; keep a bit for each key if that matters.
