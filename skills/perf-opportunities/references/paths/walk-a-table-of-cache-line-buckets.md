# Walk a table of cache line buckets

Problem: Visit every entry of a hash table; the buckets of 64 bytes lie side by side, the entries anywhere.

Search words: iteration, memory-level parallelism

## Versions

- **A**: bucket after bucket, without any request in advance
- **B**: on entering a bucket all its entries are requested, then visited
- **C** `redis-137`: on entering a bucket the entries of the next bucket are requested, and the bucket after that one
- **D** `redis-137`: the same with the entries 2 buckets ahead and the bucket 4 ahead
- **E** `redis-137`: the same with the entries 4 buckets ahead and the bucket 8 ahead
- **F** `seastar-082`: the entries of 32 buckets are gathered in a list; each is requested 8 places before its turn
- **G** `redis-137`: entries 2 buckets ahead, and the values of the entries 1 bucket ahead

## Go straight to

- shape: the visit reads one field of the entry (2 to 5 ns): **A**. Gain over B 1.22-1.40x, C 1.23-1.78x, D 1.41-1.96x, E 1.20-1.99x, F 1.41-1.72x.
- shape: the visit works on the entry for about 20 ns; size: 7,000 entries, which fit the cache: **A**. Gain over B 0.96-0.98x, C 0.99-1.00x, D 1.01-1.02x, E 1.01-1.02x, F 1.01-1.02x.
- shape: the visit works on the entry for about 20 ns; size: 200,000 to 2 million entries: **E** (`redis-137`). Gain over A 1.31-4.0x, B 1.01-1.79x, C 0.97-1.10x, D 0.99-1.01x, F 1.03-1.19x.
- shape: the entry leads to a value in another place; size: up to 200,000 entries: **A**. Gain over B 1.15-1.35x, C 1.25-1.68x, D 1.38-1.82x, E 1.36-1.81x, F 1.41-1.53x, G 1.65-2.4x.
- shape: the entry leads to a value in another place; size: 2 million entries: **D** (`redis-137`). Gain over A 1.19-1.22x, B 1.28-1.32x, C 1.10-1.14x, E 0.97-1.04x, F 1.32-1.37x, G 1.03-1.10x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `scan-of-a-table-in-small-calls` if each call visits one bucket and the caller comes back later.
- See the path `walk-every-chain` if each bucket is a chain of nodes.
- See the path `records-visited-in-each-round` if only the records with a certain mark are wanted.
- Entries of 64 bytes, about 5 for each bucket.
- Requests help only if the visit takes long enough. A visit that reads one field took 1.1 to 2 times as long with them at every size.
- The best distance depends on the machine and on the length of the visit; D and E lie within 3% of each other in most cases.
