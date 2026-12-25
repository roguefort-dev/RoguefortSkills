# Records visited in each round

Problem: Go through all records in each round and work on those that have a certain fact set.

Search words: active list, sparse, tag, linked list, ecs

## Versions

- **A**: the records are linked in a list, and the fact stands in the record
- **B** `pcsx2-180`: an array of pointers to the records
- **C** `pcsx2-180` + `seastar-082` + `redis-137` + `duckdb-116`: an array of pointers; the record six places ahead is fetched early
- **D** `pcsx2-180` + `nginx-039`: the fact stands in a free low bit of each pointer, and only records that have it are touched. Not if the fact changes and nobody can find the pointers to the record.
- **E** `pcsx2-180` + `nginx-039` + `seastar-082`: the same, and the records ahead that have the fact are fetched early. Not if the fact changes and nobody can find the pointers to the record.
- **F** `pcsx2-180`: the records themselves lie side by side in an array. Needs a storage order of its own.

## Go straight to

- size: about 1,000 records; rate: up to 1 in 3 has the fact: **D** (`pcsx2-180` + `nginx-039`). Gain over A 4.0-13x, B 1.84-2.3x, C 1.70-2.6x, E 1.90-6.5x, F 1.25-2.1x.
  - If the fact changes and nobody can find the pointers to the record: **F** (`pcsx2-180`). Gain over A 3.2-7.0x, B 1.09-1.47x, C 0.80-1.53x. Slower than C in "1000 records, 2% with the fact" (compiled with AVX-512).
    - If the storage order is given: **B** (`pcsx2-180`). Gain over A 2.2-6.2x, C 0.74-1.21x. Slower than C in "1000 records, 2% with the fact" (compiled with AVX-512).
- size: hundreds of thousands of records; rate: up to 1 in 3 has the fact: **D** (`pcsx2-180` + `nginx-039`). Gain over A 18-76x, B 1.95-5.0x, C 1.91-6.2x, E 1.58-5.0x, F 1.99-8.4x.
  - If the fact changes and nobody can find the pointers to the record: **B** (`pcsx2-180`). Gain over A 9.0-16x, C 0.98-1.41x, F 1.02-1.68x.
- Anything else: **B** (`pcsx2-180`), the best over all measured cases without special needs. Gain over A 2.2-16x.

## Notes

- See the path `walk-a-table-of-cache-line-buckets` if every entry of a hash table is visited.
- The records of A to E lay in random order over the heap. From an array the processor can load several of them at once; in a list each address stands in the record before.
- The times with 250,000 records differ by up to two times between two runs; D was ahead in both while a part of the records had the fact.
- If all records have the fact, take any array of B to F; none was ahead in both builds.
- Mask the bit away before a pointer is used, and be sure that every record starts at an even address.
- Only the first cache line of each record was read, so even 250,000 of them fit into the last cache. Larger sets were not timed.
- F had a copy of all records of its own beside those of A to E. Whether this cost it time with 250,000 records was not measured.
