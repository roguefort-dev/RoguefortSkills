# Many records in small tables

Problem: Keep many records that mostly have the same fields.

Search words: hidden class, schema, shape

## Versions

- **A**: a hash table for each record, with hash, key and value in each slot
- **B** `folly-080`: a dense list of entries for each record, and a small array of one-byte positions in front of it
- **C** `redis-073`: the names stand once for all records, and a record holds only its values; another order gives a record a table of its own
- **D** `bevy-044`: a record holds its values and the number of a shape; each shape remembers which shape follows when a field is added

## Go straight to

- use: read a field by its name: **A**. Gain over B 1.34-1.89x, C 0.89-1.95x, D 0.87-2.1x. Slower than C in "30000 records, 20 fields, one order: field read" (compiled with AVX-512), D in "30000 records, 20 fields, 1 in 5 in another order: field read" (compiled for plain x86-64).
- use: walk over all fields of a record: **D** (`bevy-044`). Gain over A 1.25-3.9x, B 1.05-2.1x, C 0.86-1.31x. Slower than C in "200 records, 5 fields, one order: walk" (compiled with AVX-512).
- use: make records; size: about 5 fields: **A**. Gain over B 1.76-2.0x, C 1.05-1.62x, D 1.03-1.39x.
- use: make records; size: about 20 fields: **D** (`bevy-044`). Gain over A 1.54-1.85x, B 2.9-3.4x, C 0.87-1.53x. Slower than C in "200 records, 20 fields, one order: made" (compiled for plain x86-64).
- use: memory for each record (fewest bytes per record): **D** (`bevy-044`). Gain over A 3.1-4.2x, B 2.8-3.2x, C 1.00-1.53x.
- Anything else: **D** (`bevy-044`), the best over all measured cases without special needs. Gain over A 0.48-3.9x. Slower than A in "200 records, 5 fields, one order: field read" (compiled with AVX-512).

## Notes

- Records with ever new sets of fields make ever new shapes: set a limit, and give such records a table of their own.
- In C a record can have fewer values than there are names: compare the place with the number of its values before it is read.
- One-byte positions in B allow at most 255 fields.
- Not exactly the same result: within the order in which a walk meets the fields.
