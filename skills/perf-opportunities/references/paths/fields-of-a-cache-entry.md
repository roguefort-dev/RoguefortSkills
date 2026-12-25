# Fields of a cache entry

Problem: Look up entries of a cache by number: test the state, compare the key, read the value, sometimes change the weight.

Search words: struct layout, cache line, packed

## Versions

- **A**: each entry has a field for every feature (links, two times, an end of life), used or not, and a field for its state
- **B** `haproxy-050`: all fields, but in 32 bits where that is enough, and in an order without gaps
- **C** `envoy-040`: a type of its own with only the fields that this cache uses, and the state
- **D** `envoy-040` + `seastar-039`: only these fields; two values that no key can have stand for the states "retired" and "dead". Not if every value of the key can occur.
- **E** `envoy-040` + `redis-071`: only these fields; the state lies in two bits of the weight

## Go straight to

- size: any; use: speed counts: **E** (`envoy-040` + `redis-071`). Gain over A 1.06-1.13x, B 1.09-1.17x, C 1.02-1.10x, D 0.91-0.98x.
- size: any; use: memory counts (fewest bytes): **E** (`envoy-040` + `redis-071`). Gain over A 3.0x, B 2.0x, C 1.33x, D 1.00x.

## Notes

- See the path `key-in-the-entry-and-in-the-object` if the value lies in an object that knows its key.
- C, D and E need one type for each set of features in use; choose it when the cache is made.
- In D a retired entry has lost its key. In E the weight has two bits less.
- B is only for weights, links and times that fit in 32 bits.
