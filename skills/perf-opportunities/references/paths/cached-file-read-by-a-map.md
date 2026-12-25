# Cached file read by a map

Problem: Read pieces at random places of a file whose pages are mostly in memory.

Search words: mmap, pread, page cache, page fault, random access

## Versions

- **A**: a system call for each piece
- **B** `victoriametrics-097`: a bitmap notes the pages that were read; if all are marked, the piece is copied from the mapping, else by a call, which then sets the marks. Not if the file can be made shorter by others, or if a read error must come back as an error code.
- **C**: the piece is copied from the mapping without a test. Not if pages may be missing from memory and the thread must not stand still. Not if the file can be made shorter by others, or if a read error must come back as an error code.

## Go straight to

- size: pieces of about 100 bytes; threads: 1: **C**. Gain over A 311x, B 1.26-1.28x.
  - If pages may be missing from memory and the thread must not stand still: **B** (`victoriametrics-097`). Gain over A 244-247x.
    - If the file can be made shorter by others, or if a read error must come back as an error code: **A**.
- size: pieces of about 100 bytes; threads: 8: **B** (`victoriametrics-097`). Gain over A 455-489x, C 0.98-1.06x.
  - If the file can be made shorter by others, or if a read error must come back as an error code: **A**.
- size: pieces of 4 KB or more: **B** (`victoriametrics-097`). Gain over A 3.8-132x, C 1.03-1.26x.
  - If the file can be made shorter by others, or if a read error must come back as an error code: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `random-pages-of-an-open-file` if whole pages are read and all are in memory.
- See the path `scattered-reads-past-the-file-cache` if the blocks come from the disk.
- See the path `few-pages-of-a-file` if the file is opened for a few pages and closed again.
- Measured on Windows with all pages in memory and marked.
- The system can drop a marked page again: clear the bitmap from time to time.
