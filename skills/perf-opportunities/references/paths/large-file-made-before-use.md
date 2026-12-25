# Large file made before use

Problem: Make a file of a known large size that will be filled later.

Search words: fallocate, preallocate, sparse, truncate, zeroing

## Versions

- **A**: zeros are written over the whole length
- **B**: only the size of the file is set
- **C** `aeron-121`: the file is marked as sparse, then its size is set

## Go straight to

- size: 256 MB; use: only making the file: **C** (`aeron-121`). Gain over A 168-172x, B 1.25-1.41x.
- size: 256 MB; use: making the file and one write near its end: **C** (`aeron-121`). Gain over A 135-147x, B 145-158x.
- size: 256 MB; use: making the file and filling it from start to end: **B**. Gain over A 1.94x, C 0.99-1.02x.
- Anything else: **C** (`aeron-121`), the best over all measured cases without special needs. Gain over A 1.90-172x.

## Notes

- See the path `scratch-data` if the data may stay in memory.
- A writes everything twice if the file is filled afterwards.
- In a sparse file no room is reserved. A later write can fail because the disk is full.
- Measured on Windows with NTFS, where a write behind the end of the written part first fills the gap with zeros. Other file systems do this without zeros.
