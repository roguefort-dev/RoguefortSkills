# Loads repeated in straight code

Problem: Find the loads in straight code whose result is known already, because the same field of the same object was loaded or stored before and no store to this field, of any object, came between.

Search words: alias analysis, load elimination

## Versions

- **A**: one list of all known facts, searched from end to end for each load; a store deletes the facts of its field
- **B**: the same list, but only the last 32 facts are kept. Not if every repeated load must be found.
- **C**: the same list, cut at the last 200 facts. Not if every repeated load must be found.
- **D** `duckdb-001`: a list for each field, reached with the number of the field; a store empties the list
- **E** `sqlite-052`: one hash table for all facts; a store only raises a counter of its field, and facts with an older count are no longer valid
- **F** `jemalloc-006` + `sqlite-052`: 64 fixed places chosen by a hash; a new fact overwrites what stands there; counters for the stores. Not if every repeated load must be found.

## Go straight to

- size: about 60 loads and stores in a row: **F** (`jemalloc-006` + `sqlite-052`). Gain over A 7.9-9.1x, B 5.1-7.4x, C 5.6-9.0x, D 8.6-9.7x, E 2.0-2.5x.
  - If every repeated load must be found: **E** (`sqlite-052`). Gain over A 3.4-4.0x, D 3.4-4.8x.
- size: 1,000 loads and stores or more: **F** (`jemalloc-006` + `sqlite-052`). Gain over A 20-110x, B 7.3-12x, C 21-53x, D 2.7-8.2x, E 5.9-16x.
  - If every repeated load must be found: **D** (`duckdb-001`). Gain over A 4.6-16x, E 1.14-2.9x.
- Anything else: **E** (`sqlite-052`), the best over all measured cases without special needs. Gain over A 1.62-12x.

## Notes

- See the path `property-of-a-character` if a fixed property of a small whole number is looked up.
- The fixed places lose more and more facts as the code gets longer: with thousands of loads they find only a small part.
- The lists of D and the counters of E and F need fields with small numbers from a known range.
- Not exactly the same result: within the number of repeated loads that are found; a load that is reported is always a true repeat.
