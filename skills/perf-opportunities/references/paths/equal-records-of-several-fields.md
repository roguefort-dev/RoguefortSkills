# Equal records of several fields

Problem: Give each record of several fields and a list the number of the first record that is equal to it.

Search words: composite key, first occurrence

## Versions

- **A**: each record is compared with all different ones so far
- **B**: a list of the different records for each value of one field; a record is compared with all of its list
- **C** `redis-003`: one hash set, but one field is missing in the hash
- **D** `redis-003`: one hash set with every field in the hash, a multiplication and an addition for each
- **E** `redis-003` + `abseil-061`: the same with a hash that folds a wide product
- **F** `redis-003` + `abseil-061` + `sqlite-003`: the same; the hash is kept in the table and compared first

## Go straight to

- size: 4 records: **A**. Gain over B 1.17-1.45x, C 1.42-1.93x, D 1.25-1.94x, E 1.42-1.98x, F 1.54-2.1x.
- size: 60 records; shape: the field of B has many values: **B**. Gain over A 1.11-2.3x, C 1.21-1.34x, D 1.17-1.36x, E 1.17-1.40x, F 1.06-1.53x.
- size: 60 records; shape: the field of B has one value: **D** (`redis-003`). Gain over A 1.47-4.4x, B 2.5-6.9x, C 0.98-5.1x, E 1.01-1.21x, F 0.95-1.29x.
- size: 2,000 records or more; hits: only a few different records: **B**. Gain over A 1.13-1.50x, C 1.10-1.17x, D 1.08-1.28x, E 1.09-1.18x, F 1.14-1.25x.
- size: 2,000 records or more; hits: half of the records or more are different: **D** (`redis-003`). Gain over A 13-104x, B 2.4-177x, C 1.00-108x, E 1.08-1.80x, F 1.08-1.68x.
- Anything else: **D** (`redis-003`), the best over all measured cases without special needs. Gain over A 0.52-104x. Slower than A in "4 records, 6 different ones" (compiled with AVX-512).

## Notes

- See the path `equal-instructions-joined` if every record has the same few small fields.
- See the path `methods-found-by-name-in-a-type` if a few names are looked up in a list, and equal records are not joined.
- A field that is missing in the hash gives a right result, but all records that differ only there meet in one place.
