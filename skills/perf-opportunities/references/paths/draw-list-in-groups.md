# Draw list in groups

Problem: Group a list of items to draw by their state: item numbers in the order of the states, and one entry with start and count for each state.

Search words: instancing, counting sort, sort key

## Versions

- **A**: wide records are sorted by comparing three fields one after the other
- **B** `haproxy-050` + `filament-003`: the three fields are packed into one 64-bit key; small records of key and item number are sorted. Not if the fields of a state do not fit into 64 bits together.
- **C** `filament-003`: key, place and item number in one word of 128 bits, sorted as whole numbers. Not if the fields of a state do not fit into 64 bits together.
- **D** `envoy-017`: a hash map with a list for each state; only the states are sorted
- **E** `envoy-017` + `duckdb-078`: the same, but map and lists are kept for the next picture and only emptied
- **F** `meshopt-078`: states get numbers from a hash map and are counted; the counts become start places, then each item is put at its place

## Go straight to

- hits: a list holds nearly all states, each with several items or more: **E** (`envoy-017` + `duckdb-078`). Gain over A 3.1-16x, B 1.59-4.7x, C 2.6-7.4x, D 1.15-5.6x, F 1.20-1.77x.
- hits: nearly every item has its own state, in any order: **C** (`filament-003`). Gain over A 2.3-3.3x, B 1.00-1.36x, D 3.1-6.3x, E 1.71-4.9x, F 1.40-2.1x.
  - If the fields of a state do not fit into 64 bits together: **F** (`meshopt-078`). Gain over A 1.54-1.73x, D 2.2-3.1x, E 0.95-2.7x.
- hits: a list holds only a part of hundreds of states, each in runs of about 20 items; size: up to about 3,000 items: **F** (`meshopt-078`). Gain over A 1.95-5.1x, B 1.11-3.0x, C 1.64-2.7x, D 1.97-2.4x, E 1.53-2.1x.
- Anything else: **F** (`meshopt-078`), the best over all measured cases without special needs. Gain over A 1.54-12x.

## Notes

- See the path `draw-calls-for-a-list` for the number of calls that each order gives.
- Items of one state keep their order: A and B need a stable sort for that, C does not, because the place is part of its word.
- E keeps lists of states that no longer occur; drop them from time to time.
- D, E and F were measured with the state packed into 64 bits as key of the hash map; with a wider key only the hashing changes.
