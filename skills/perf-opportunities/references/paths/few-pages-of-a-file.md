# Few pages of a file

Problem: Open a file and read about one page in a hundred, at known places.

Search words: mmap, pread, random access, page fault, madvise

## Versions

- **A**: the whole file is read into new memory first
- **B**: one read call for each page
- **C** `zstd-035`: the file is mapped, and only the pages that are needed are touched

## Go straight to

- size: files of about 4 MB, some ten pages of them: **B**. Gain over A 19x, C 1.43-1.46x.
- size: files of about 256 MB, hundreds of pages of them: **C** (`zstd-035`). Gain over A 36-37x, B 1.29-1.33x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 19-28x.

## Notes

- See the path `read-or-map-file` if the whole file is needed.
- See the path `random-pages-of-an-open-file` if the file stays open and is asked again and again.
- See the path `cached-file-read-by-a-map` if the file stays open, and its pages are mostly in memory.
- Measured on Windows with the file in the memory of the system. From a disk, a call can ask for several pages at once; a map waits for each page.
- If another program makes a mapped file shorter, touching the missing part stops the program with a fault.
