# Delete all entries

Problem: Empty a cache with a hash table and a list by age, whose entries were allocated one by one.

Search words: arena, bulk free, lru

## Versions

- **A**: each entry is taken out of its chain and out of the list, then freed
- **B** `ppsspp-136`: the list is walked once and the entries only freed; then the table and both ends of the list are reset
- **C** `duckdb-079`: the entries come from large chunks; the chunks are dropped and the table is reset. Not if entries are also deleted one by one all the time.
- **D** `memcached-009`: only a generation number goes up; older entries count as missing and are freed when an insert meets them. Takes more memory.

## Go straight to

- size: a table about as large as the number of entries: **C** (`duckdb-079`). Gain over A 1.50-6.4x, B 1.32-6.3x, D 1.11-2.5x.
  - If entries are also deleted one by one all the time: **D** (`memcached-009`). Gain over A 0.65-2.7x, B 0.69-2.6x. Slower than A in "300000 entries, table for 300000, ns per entry and round" (compiled for plain x86-64), B in "300000 entries, table for 300000, ns per entry and round" (compiled for plain x86-64).
    - If memory is tight: **A**. Gain over B 0.88-1.06x. Slower than B in "10000 entries, table for 10000, ns per entry and round" (compiled for plain x86-64).
- size: a table about 100 times larger than the number of entries: **D** (`memcached-009`). Gain over A 2.5-5.6x, B 7.1-7.4x, C 2.8-4.0x.
  - If memory is tight: **C** (`duckdb-079`). Gain over A 0.62-1.98x, B 1.79-2.6x. Slower than A in "10000 entries, table for 1000000, ns per entry and round" (compiled for plain x86-64).
    - If entries are also deleted one by one all the time: **A**. Gain over B 1.29-2.9x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- With D old entries stay in memory until their chain is visited, and still stand in the list by age: every walk over that list must skip them.
- B and C are only right if nobody else still points to an entry. If entries own other memory, C must give that back first.
- Count the generation of D in 64 bits: if a short number wraps around, old entries live again.
