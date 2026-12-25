# Random pages of an open file

Problem: Read pages at random places of a large file that stays open.

Search words: pread, mmap, page cache, page fault, direct io

## Versions

- **A**: a read call with its own position for each page
- **B** `rocksdb-156`: the file is mapped once, and the pages are read in place. Not if others can make the file shorter, or if a read error must come back as an error code.

## Go straight to

- size: any; threads: 1 to 16: **B** (`rocksdb-156`). Gain over A 10-61x.
  - If others can make the file shorter, or if a read error must come back as an error code: **A**.

## Notes

- See the path `cached-file-read-by-a-map` if the pieces are small, or if pages may be missing from memory.
- See the path `few-pages-of-a-file` if the file is opened for each job.
- Measured on Windows with a file of 256 MB in the memory of the system and pages that were touched before. With pages missing, each first touch waits for the disk and cannot be told apart from a slow program.
- Each thread opened the file for itself, because Windows lets only one read at a time through one handle.
