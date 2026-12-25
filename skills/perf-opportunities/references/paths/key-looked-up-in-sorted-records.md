# Key looked up in sorted records

Problem: Find a key by halving in a sorted list of records, and read a counter or the whole value behind it.

Search words: struct of arrays, value separation

## Versions

- **A**: an array of records, each with key and value
- **B** `rocksdb-058`: all keys in one array, all values in another. Needs a storage order of its own.
- **C** `tigerbeetle-043`: key and counter together in one array, the cold rest of the value in another. Needs a storage order of its own.

## Go straight to

- use: is the key there, or the whole value is read: **B** (`rocksdb-058`). Gain over A 1.09-4.7x, C 1.10-2.5x.
  - If the storage order is given: **A**.
- use: one small field is read after the search; size: values of up to 64 bytes, or up to 10,000 records: **B** (`rocksdb-058`). Gain over A 1.09-2.5x, C 0.96-1.40x.
  - If the storage order is given: **A**.
- use: one small field is read after the search; size: 200,000 records with values of 256 bytes: **C** (`tigerbeetle-043`). Gain over A 2.7-3.0x, B 1.40-1.52x.
  - If the storage order is given: **A**.
- use: a pass over all records that reads everything: **A**. Gain over B 0.73-1.32x, C 0.91-1.46x. Slower than B in "100 records, values of 256 bytes: a pass that reads everything" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `width-of-search-nodes` if only the keys are searched and the layout of the keys can change.
- In C the counter must be the field that is asked for most.
- Seven of eight searches found their key.
- In C the cold part keeps 8 unused bytes for each record here, which costs it a little in a pass over everything.
