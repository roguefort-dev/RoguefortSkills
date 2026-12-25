# Small records appended and read once

Problem: Collect small records of 24 bytes in a list, read them in order, and give the list up.

Search words: chunked, linked list, arena, vector growth

## Versions

- **A**: an object is allocated for each record, and the list holds its address
- **B** `luajit-101`: the records lie one after the other in a single array that grows. Not if the address of a record must stay valid while the list grows.
- **C** `luajit-101`: the same, and the array is only emptied for the next list. Not if the address of a record must stay valid while the list grows. Not if a list is still in use when the next one is made.
- **D** `luajit-101`: an array for each field. Not if the address of a record must stay valid while the list grows.
- **E** `luajit-101`: an array for each field, only emptied for the next list. Not if the address of a record must stay valid while the list grows. Not if a list is still in use when the next one is made.
- **F** `duckdb-079`: objects are cut from blocks of 64 KB that are freed together, and the list holds addresses
- **G** `seastar-002`: the list consists of chunks of 512 records
- **H** `rocksdb-073`: the first 8 records lie inside the list object, the others in an array that grows. Not if the address of a record must stay valid while the list grows.

## Go straight to

- size: 2 or 3 records; use: read once: **C** (`luajit-101`). Gain over A 11-12x, B 4.4x, D 14-15x, E 1.21-1.22x, F 11x, G 7.6-8.0x, H 1.18-1.25x.
  - If the address of a record must stay valid while the list grows: **G** (`seastar-002`). Gain over A 1.44-1.49x, F 1.40-1.46x.
- size: 2 or 3 records; use: read several times: **H** (`rocksdb-073`). Gain over A 8.8-9.0x, B 3.6-3.8x, C 1.13-1.31x, D 11-12x, E 1.29-1.55x, F 8.6-8.8x, G 6.2-6.4x.
  - If the address of a record must stay valid while the list grows: **G** (`seastar-002`). Gain over A 1.41-1.43x, F 1.37-1.40x.
- size: about 30 records: **C** (`luajit-101`). Gain over A 24x, B 5.0-5.1x, D 15-17x, E 1.51-1.55x, F 6.5-6.6x, G 2.7x, H 4.2-4.5x.
  - If the address of a record must stay valid while the list grows: **G** (`seastar-002`). Gain over A 8.8-8.9x, F 2.4x.
- size: 2,000 records or more: **C** (`luajit-101`). Gain over A 7.6-29x, B 1.11-6.6x, D 1.51-6.9x, E 1.24-1.77x, F 1.32-7.2x, G 1.16-5.7x, H 1.16-6.3x.
  - If the address of a record must stay valid while the list grows: **G** (`seastar-002`). Gain over A 4.9-14x, F 1.04-1.39x.
- Anything else: **G** (`seastar-002`), the best over all measured cases without special needs. Gain over A 1.41-14x.

## Notes

- The memory that C and E keep is as large as the longest list so far. Give it back after an unusual one.
- The records were read as a whole. Arrays for each field are for loops that read only some of the fields.
- G takes a chunk of 12 KB also for a list of 3 records. H keeps room for 8 records in every list object, also in an empty one.
