# Records with four fields

Problem: Work on all four float fields of each record, record after record.

Search words: aos, soa, transpose, aosoa

## Versions

- **A**: one record at a time
- **B**: the same loop, but the compiler may make vectors of it
- **C**: each field of eight records is collected with a gather instruction. Needs AVX2.
- **D** `box2d-046`: eight whole records are loaded and turned in registers, so that each register holds one field. Needs AVX2.
- **E** `faiss-066`: the records are stored in blocks of eight, field after field inside a block. Needs a storage order of its own. Needs AVX2.
- **F**: a column for each field. Needs a storage order of its own. Needs AVX2.

## Go straight to

- size: a few thousand records: **F**. Gain over A 4.1-4.6x, B 1.40-4.2x, C 8.8-9.5x, D 1.73-1.76x, E 1.30-1.31x.
  - If the storage order is given:
    - Compiled for plain x86-64: **D** (`box2d-046`). Gain over A 2.3x, B 2.4x, C 5.4x.
      - On a processor without AVX2: **A**. Gain over B 1.02x.
    - Compiled with AVX-512 allowed: **B**. Gain over A 3.3x, C 6.3x, D 1.23x.
- size: a million records:
  - Compiled for plain x86-64: **D** (`box2d-046`). Gain over A 2.4x, B 2.4x, C 5.5x, E 1.42x, F 1.24x.
    - On a processor without AVX2: **A**. Gain over B 1.01x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 2.6x, C 5.7x, D 1.13x, E 1.60x, F 1.47x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.98-3.3x.

## Notes

- See the path `one-field-of-records-with-four` if only one of the fields is needed.
- See the path `listed-records-with-four-fields` if the records come from a list of places.
- A was kept from vectors on purpose. A build for old processors did not make vectors of B, a build for AVX-512 did.
- The last records, if their number is no multiple of eight, need a loop of their own.
