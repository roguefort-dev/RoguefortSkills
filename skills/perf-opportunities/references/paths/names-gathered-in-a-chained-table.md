# Names gathered in a chained table

Problem: Fill a hash table with chains, whose final size is not known at the start.

Search words: rehash, capacity

## Versions

- **A**: 8,192 buckets, whatever comes
- **B**: 64 buckets, and the table never grows
- **C** `mgba-168`: the number of buckets doubles at three quarters; each entry is copied to a new node
- **D** `mgba-168`: the same, but the nodes are kept and only linked anew; each name is hashed again
- **E** `abseil-003`: the hash is kept in the node; at doubling one bit of it sends each entry to one of two buckets
- **F** `redis-027`: both tables live for a while; each insert moves two chains
- **G** `duckdb-011`: the number of buckets is right from the start. Not if the number of names is not known before.

## Go straight to

- size: about 20 names: **B**. Gain over A 6.9-7.0x, C 1.06-1.11x, D 1.06-1.09x, E 1.06-1.10x, F 1.07-1.10x, G 0.99-1.00x.
- size: a thousand names and more; use: the time to fill counts: **G** (`duckdb-011`). Gain over A 1.26-2.1x, B 1.17-1.23x, C 2.4-2.8x, D 1.37-1.65x, E 1.21-1.45x, F 1.23-1.32x.
  - If the number of names is not known before: **F** (`redis-027`). Gain over A 0.97-1.58x, B 0.89-1.00x, C 1.89-2.1x, D 1.05-1.26x, E 0.93-1.11x. Slower than B in "1000 names, fill" (compiled for plain x86-64).
- size: a thousand names and more; use: the slowest insert counts: **G** (`duckdb-011`). Gain over A 1.00-3.0x, C 24-1650x, D 3.6-476x, E 1.85-312x, F 1.23-44x.
  - If the number of names is not known before: **A**. Gain over C 24-741x, D 3.6-214x, E 1.85-140x, F 1.23-19x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `chain-with-the-last-found-in-front` if names are mostly looked up and the table is finished.
- While two tables live, every search must look in both, and a walk over all entries too.
- One large bucket array for many small tables wastes memory and pushes other data out of the cache.
- Not exactly the same result: within the order of the names in a chain.
