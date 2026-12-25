# Listed records with four fields

Problem: Work on all four float fields of records whose places stand in a list.

Search words: transpose, soa, aos, deinterleave

## Versions

- **A**: one record at a time
- **B**: the same loop, but the compiler may make vectors of it
- **C**: each field of eight records is collected with a gather instruction. Needs AVX2.
- **D** `box2d-046`: eight whole records are loaded, each with one load, and turned in registers, so that each register holds one field. Needs AVX2.
- **E** `faiss-066`: the records are stored in blocks of eight, field after field; four gathers for eight records. Needs a storage order of its own. Needs AVX2.
- **F**: a column for each field; four gathers for eight records. Needs a storage order of its own. Needs AVX2.

## Go straight to

- size: a list out of a few thousand records: **D** (`box2d-046`). Gain over A 2.5x, B 2.5-2.6x, C 4.1-4.5x, E 4.1-4.7x, F 4.4-4.8x.
  - On a processor without AVX2: **A**. Gain over B 1.01x.
- size: a list out of a million records: **D** (`box2d-046`). Gain over A 1.56-2.1x, B 1.90-2.4x, C 2.1-2.5x, E 5.5-7.3x, F 7.0-8.1x.
  - On a processor without AVX2: **A**. Gain over B 1.22x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `records-with-four-fields` if the records are taken in their order.
- See the path `one-field-of-records-with-four` if one field of all records is added up.
- The gathers do not test the places: a wrong place in the list reads foreign memory.
- With a million records the times differ by up to two times between two runs; D was ahead in both.
