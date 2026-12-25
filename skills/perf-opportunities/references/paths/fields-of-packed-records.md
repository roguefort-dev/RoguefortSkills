# Fields of packed records

Problem: Read some fields of every record; each field is stored as a length and its bytes, one behind the other.

Search words: length prefix

## Versions

- **A**: for each wanted field a walk from the start of the record, from length to length
- **B** `postgresql-035`: one walk finds the positions of all fields of the record first
- **C** `postgresql-035`: the positions are found up to the wanted field and kept; a later field goes on from there
- **D** `postgresql-035`: the wanted fields are taken in rising order with one cursor
- **E**: each record begins with the end position of every field. Not if the format of the records is given.
- **F** `duckdb-025`: each field has a column of its own; only the wanted columns are read. Needs a storage order of its own.

## Go straight to

- use: only the first two fields are read: **F** (`duckdb-025`). Gain over A 3.6-30x, B 6.7-100x, C 5.4-31x, D 3.6-28x, E 4.3-23x.
  - If the storage order is given: **A**. Gain over B 1.26-15x, C 0.93-1.51x, D 0.78-1.04x, E 0.74-1.22x. Slower than D in "25,000 records of 64 fields, read: first 2" (compiled with AVX-512), E in "25,000 records of 64 fields, read: first 2" (compiled with AVX-512).
- use: a few fields in the middle or the last one are read: **F** (`duckdb-025`). Gain over A 6.3-199x, B 6.2-205x, C 8.0-186x, D 5.7-202x, E 3.5-25x.
  - If the storage order is given: **E**. Gain over A 0.89-19x, B 0.88-21x, C 1.14-23x, D 0.81-19x. Slower than A in "200 records of 4 fields, read: 3 in the middle" (compiled with AVX-512), B in "200 records of 4 fields, read: 3 in the middle" (compiled with AVX-512), D in "200 records of 4 fields, read: 3 in the middle" (compiled with AVX-512).
    - If the format of the records is given: **D** (`postgresql-035`). Gain over A 0.97-1.96x, B 0.97-1.46x, C 0.91-2.4x.
- use: all fields are read: **F** (`duckdb-025`). Gain over A 6.1-82x, B 6.2-20x, C 7.3-22x, D 5.5-17x, E 6.7-20x.
  - If the storage order is given: **D** (`postgresql-035`). Gain over A 1.04-14x, B 1.09-1.40x, C 1.17-1.55x, E 1.06-1.30x.
- Anything else: **D** (`postgresql-035`), the best over all measured cases without special needs. Gain over A 0.96-14x.

## Notes

- D needs the wanted fields sorted by their place in the record.
- Columns are for reading many records in a row. To fetch one whole record they need a load for each field.
- The columns here hold numbers of 8 bytes, finished for use. Columns of texts with different lengths also need a list of positions, and gain less.
- The end positions of E have 16 bits: records above 64 KB need wider ones.
