# Entries hashed again on growth

Problem: A hash table grows: every entry is put into a table of twice the size, and its hash is made from a key that lies elsewhere.

Search words: rehash, stored hash, pointer chasing

## Versions

- **A**: one entry after the other: read the key, hash it, put it into its new bucket
- **B** `haproxy-140`: the keys of one bucket are read before any of them is used
- **C** `haproxy-140`: the same for four buckets
- **D**: the entries of four buckets are collected, and no key is read early
- **E** `duckdb-116`: a prefetch for each key of the next four buckets, then the work
- **F** `duckdb-116`: the same for eight buckets
- **G** `haproxy-140` + `duckdb-116`: prefetches for the keys, then for the new buckets
- **H** `haproxy-140` + `duckdb-116`: the keys are read first, and the new buckets get a prefetch

## Go straight to

- size: up to 100,000 entries: **A**. Gain over B 0.96-1.38x, C 0.96-1.24x, D 0.96-1.18x, E 1.00-1.32x, F 0.95-1.35x, G 1.01-1.37x, H 0.96-1.31x.
- size: 2,000,000 entries: **E** (`duckdb-116`). Gain over A 1.67-1.70x, B 1.52-1.85x, C 1.04-1.06x, D 1.55-1.61x, F 1.19-1.21x, G 0.98-1.01x, H 1.06-1.08x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `resize-without-reading-keys` if the table can keep enough bits of each hash.
