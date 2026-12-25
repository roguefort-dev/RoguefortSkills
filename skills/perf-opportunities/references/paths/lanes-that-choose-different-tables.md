# Lanes that choose different tables

Problem: Read one value for each lane from tables, when the lanes can want different tables.

Search words: bindless, waterfall

## Versions

- **A**: each lane reads from its own table, one after the other
- **B** `ispc-043`: for each read, a loop over the different tables of the group with a gather for the lanes that want it. Needs AVX2.
- **C** `ispc-043`: one loop over the different tables around all reads of the group. Needs AVX2.
- **D** `embree-081`: the lanes of many groups are sorted into buckets by their table first. Needs AVX2.

## Go straight to

- shape: all lanes of a group want the same table: **C** (`ispc-043`). Gain over A 1.70-1.77x, B 1.13-1.17x, D 2.3-2.4x.
  - On a processor without AVX2: **A**.
- shape: a group wants two tables or more: **A**. Gain over B 1.14-3.9x, C 0.91-2.9x, D 1.62-1.76x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `batches-of-mixed-kinds` if whole queries of different kinds run in batches.
- D hands on the lanes in another order inside; the results must be written back to their places.
