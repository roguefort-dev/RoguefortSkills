# Uncached read pattern

Problem: Read 2,048 pages of 16 KB from a solid-state disk in the order of their keys, past the cache of the system.

Search words: io_uring, direct io, queue depth, nvme, async io

## Versions

- **A**: the pages lie all over the file; each one is read when it is needed
- **B** `postgresql-177`: the pages lie all over the file; 32 threads read ahead, each one page at a time
- **C** `sqlite-164`: pages with neighbouring keys lie side by side; each is read alone. Needs a storage order of its own.
- **D** `sqlite-164`: they lie side by side, and 64 pages are read with one call. Needs a storage order of its own.
- **E** `sqlite-164` + `postgresql-177`: they lie side by side, 64 pages are read with one call, and 4 threads do so at the same time. Needs a storage order of its own.

## Go straight to

- size: any: **E** (`sqlite-164` + `postgresql-177`). Gain over A 26x, B 2.5-2.7x, C 8.8-9.3x, D 1.50-1.52x.
  - If the pages lie where they lie and cannot be written in the order of their keys: **B** (`postgresql-177`). Gain over A 9.8-10x.

## Notes

- See the path `size-of-reads-from-a-disk` if a whole file is read from start to end.
- See the path `scattered-reads-past-the-file-cache` if the question is whether threads wait or one thread keeps many reads under way.
- Measured on Windows with one disk. With another disk the best number of reads at a time differs; the order of the versions should be measured again.
- Give every thread a handle of its own: Windows makes the reads through one plain handle wait for each other.
- Read ahead only what will surely be needed.
