# Move a few overlapping bytes

Problem: Move a short piece of memory whose source and target may overlap.

Search words: memmove, memcpy

## Versions

- **A**: byte by byte, in the direction that is safe
- **B**: the move function of the library
- **C** `duckstation-308`: a test for overlap: a plain copy if there is none, else byte by byte
- **D** `snappy-055`: a whole block of 16 or 64 bytes is loaded into registers, then stored. Not if bytes behind the piece must not be read or overwritten.
- **E**: steps of 16 bytes in the safe direction. Not if bytes behind the piece must not be read or overwritten.
- **F** `mimalloc-027`: one block from the start and one that ends at the end are loaded, then both are stored

## Go straight to

- size: up to 64 bytes: **D** (`snappy-055`). Gain over A 9.8-19x, B 2.2-13x, C 2.4-20x, E 1.96-7.8x, F 1.32-7.9x.
  - If bytes behind the piece must not be read or overwritten: **F** (`mimalloc-027`). Gain over A 2.4-12x, B 1.18-3.7x, C 1.24-12x.

## Notes

- See the path `copies-of-1-to-1500-bytes` if source and target never overlap.
- The whole block reads and writes 16 or 64 bytes for every length. Behind the target there must be room that may be overwritten; for a fixed length of exactly one block nothing is written too much.
- Load everything before the first store: a load after a store would read bytes that were already moved.
- Pieces of more than 64 bytes need another way.
- The byte loop is timed as a loop of single bytes. If the compiler may turn it into vector steps, it gets several times faster for pieces of a fixed length; with mixed lengths nothing changes.
