# Size of reads from a disk

Problem: Choose the size of a read for a file that is read from start to end from a solid-state disk, past the cache of the system.

Search words: direct io, block size, read-ahead, throughput

## Versions

- **A**: 4 KB with each call
- **B** `seastar-125`: 16 KB with each call
- **C** `seastar-125`: 64 KB with each call
- **D** `seastar-125`: 256 KB with each call
- **E** `seastar-125`: 4 MB with each call. Takes more memory.

## Go straight to

- threads: one, which waits for each read (most GB/s): **E** (`seastar-125`). Gain over A 25-27x, B 8.1-8.3x, C 3.1-3.4x, D 1.61-1.63x.
  - If memory is tight: **D** (`seastar-125`). Gain over A 16x, B 5.0-5.1x, C 1.94-2.1x.
- threads: 8, each with a read of its own under way (most GB/s): **D** (`seastar-125`). Gain over A 9.8-10x, B 3.7-3.8x, C 1.43-1.51x, E 0.99x.

## Notes

- See the path `uncached-read-pattern` if only some pages of the file are wanted.
- Measured on Windows with one disk. With 8 reads at a time the disk gave about 7 GB/s from 256 KB on, and larger reads added nothing. Find this size for your own disk.
- Larger reads need larger buffers, and the first bytes arrive later.
