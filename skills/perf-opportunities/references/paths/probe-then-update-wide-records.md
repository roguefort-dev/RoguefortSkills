# Probe then update wide records

Problem: Compare the key at the front of a record in a table, then add to a sum that lies at the end of the same record.

Search words: aggregation, cache line, hash table, inline key

## Versions

- **A**: a loop finds the records of a batch, a second one adds; no prefetch
- **B**: while the key is compared, the last line of the record is prefetched
- **C** `embree-034`: the same with a prefetch for writing
- **D** `duckdb-116`: the line with the key is prefetched 12 rows ahead
- **E** `duckdb-116`: the key line 12 rows ahead, and the last line while the key is compared
- **F** `haproxy-049`: the sum lies right behind the key, in the same line. Needs a storage order of its own.
- **G** `haproxy-049` + `duckdb-116`: the same, and the key line is prefetched 12 rows ahead. Needs a storage order of its own.
- **H** `folly-080`: the sums lie in an array of their own, prefetched while the key is compared. Needs a storage order of its own.

## Go straight to

- size: all records fit into the first cache: **H** (`folly-080`). Gain over A 1.01-1.18x, B 0.98-1.17x, C 1.06-1.28x, D 1.13-1.36x, E 1.25-1.45x, F 0.95-1.08x, G 1.08-1.26x.
  - If the storage order is given: **A**. Gain over B 0.96-1.04x, C 1.04-1.11x, D 1.12-1.20x, E 1.19-1.27x.
- size: the records are much larger than the caches; shape: records of 128 bytes or more: **F** (`haproxy-049`). Gain over A 1.44-1.87x, B 1.48-1.84x, C 1.55-1.88x, D 1.44-1.74x, E 1.48-1.81x, G 0.96-1.09x, H 1.33-1.59x.
  - If the storage order is given: **A**. Gain over B 0.98-1.03x, C 0.99-1.08x, D 0.93-1.01x, E 0.97-1.06x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `insert-groups-in-batches` if new keys are inserted.
- In the first cache every prefetch only costs time.
- With records of one line and a large table, sums in an array of their own were the slowest version in every run: they add a second miss.
- Every key was in the table, and about one in twenty stood one record further on. The measured loop never ends for a key that is missing; a real one must stop at an empty place.
