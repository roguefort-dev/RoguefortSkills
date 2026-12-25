# Scratch data

Problem: Write temporary data piece by piece and read it back once.

Search words: spill, temporary file, page cache

## Versions

- **A**: all pieces go to a temporary file
- **B** `sqlite-162`: pieces go to a buffer in memory; when more than 8 MB have come, all goes to a file
- **C**: all pieces stay in memory. Not if the data can grow larger than the free memory.

## Go straight to

- size: 16 KB to 4 MB, below the limit of B: **B** (`sqlite-162`). Gain over A 2.1-890x, C 0.98-1.02x.
- size: 64 MB, above the limit of B: **C**. Gain over A 2.0-2.2x, B 2.1-2.2x.
  - If the data can grow larger than the free memory: **A**. Gain over B 1.00-1.02x.
- Anything else: **B** (`sqlite-162`), the best over all measured cases without special needs. Gain over A 0.98-890x.

## Notes

- Below its limit B runs the code of C.
- Measured on Windows with NTFS. No version waits until the disk has the data, and removing the file is not in the times.
