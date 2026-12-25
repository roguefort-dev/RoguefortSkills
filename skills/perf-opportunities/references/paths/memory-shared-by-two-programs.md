# Memory shared by two programs

Problem: Make a block of memory that two programs can map, use it and drop it.

Search words: shared memory, mmap, memfd, shm

## Versions

- **A**: a mapped file in a folder
- **B**: a mapped temporary file: the system is told to keep it in memory if it can
- **C** `dolphin-130`: mapped memory that belongs to no file

## Go straight to

- size: any: **A**. Gain over B 0.89-1.07x, C 0.92-1.19x. Slower than B in "4 MB of shared memory: make, use, drop" (compiled for plain x86-64).

## Notes

- If the system writes the pages of the file to the disk in between, the file becomes far slower. With a temporary file it mostly does not, and memory without a file goes to the disk only when memory is short. How often this happens was not measured.
- Memory without a file is gone when the last program lets go of it.
- Measured on Windows with blocks of 4 and 64 MB that are written four times. At 4 MB the runs differ by as much as the versions.
