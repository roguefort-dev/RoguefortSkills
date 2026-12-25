# Marks on rows with equal keys

Problem: Mark all stored rows whose key occurs in a probe, then list the rows without a mark.

Search words: anti-join, outer join, hash join

## Versions

- **A**: each probe walks the whole chain of its key and writes every mark
- **B** `haproxy-108`: each probe walks the whole chain, but writes only a mark that is missing
- **C** `duckdb-012`: the walk ends at the first row that is marked already
- **D** `duckdb-012` + `clickhouse-022`: the same; marked chains are counted, and with all of them marked neither the rest of the probe nor the last scan is run
- **E** `duckdb-012`: one mark for the key; at the end the chains without a mark are walked, and a bitmap puts their rows in order. Not if something else reads the mark of a single row.

## Go straight to

- rate: each key is asked for about once: **E** (`duckdb-012`). Gain over A 1.29-2.6x, B 2.1-3.0x, C 1.90-2.9x, D 1.79-2.7x.
  - If something else reads the mark of a single row: **A**. Gain over B 0.99-1.76x, C 0.74-1.70x, D 0.69-1.82x. Slower than C in "1000000 rows, 100 for each key, each key asked 1 times on average: ns per probe" (compiled for plain x86-64), D in "1000000 rows, 100 for each key, each key asked 1 times on average: ns per probe" (compiled with AVX-512).
- rate: each key is asked for about ten times: **E** (`duckdb-012`). Gain over A 2.9-5493x, B 5.4-5941x, C 4.6-637x, D 4.3-609x.
  - If something else reads the mark of a single row: **D** (`duckdb-012` + `clickhouse-022`). Gain over A 0.69-9.1x, B 1.16-9.8x, C 0.99-1.51x. Slower than A in "4000 rows, 1 for each key, each key asked 10 times on average: ns per probe" (compiled for plain x86-64).
- Anything else: **D** (`duckdb-012` + `clickhouse-022`), the best over all measured cases without special needs. Gain over A 0.55-9.1x. Slower than A in "4000 rows, 1 for each key, each key asked 1 times on average: ns per probe" (compiled for plain x86-64).

## Notes

- See the path `remember-matched-rows` if each key stands once in the table, so that a probe marks one entry.
- The walk may end at a marked row only if a chain holds one key and is always marked as a whole.
- D may count a key only if it has rows. A key without rows, counted at each probe, would end the work too early.
