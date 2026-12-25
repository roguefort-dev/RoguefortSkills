# Size class of a request

Problem: Find the number of the block size that a request of n bytes gets, if the sizes are powers of two and 24 bytes.

Search words: size class, malloc, clz, tcmalloc

## Versions

- **A** `postgresql-097`: a test for the added size, then the power of two
- **B** `postgresql-097`: a table with one entry for each 8 bytes of the size

## Go straight to

- size: any: **B** (`postgresql-097`). Gain over A 1.40-4.1x.

## Notes

- See the path `memory-lost-to-rounded-sizes` if the block sizes can still be chosen.
- The table costs the same for every list of sizes, so it leaves the choice of the sizes free. It ends at a largest size (here 8 KB); larger requests need a test in front.
