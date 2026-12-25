# Read or map file

Problem: Go once through a whole file that is not open yet, from the first byte to the last.

Search words: sequential read, mmap, read-ahead, buffer size, fadvise

## Versions

- **A**: the whole file is read into new memory with one call
- **B** `aeron-124`: one buffer of 64 KB is filled again and again, and each piece is worked on before the next is read
- **C** `aeron-124`: the same with a buffer of 256 KB
- **D** `sqlite-166` + `lz4-068` + `varnish-171`: the file is mapped, and the bytes are read where the system holds them

## Go straight to

- size: files of about 64 KB: **B** (`aeron-124`). Gain over A 1.16-1.20x, C 1.09-1.10x, D 1.31-1.32x.
- size: files of 4 MB or more: **C** (`aeron-124`). Gain over A 1.76-2.3x, B 1.13-1.19x, D 2.6-3.0x.
- Anything else: **C** (`aeron-124`), the best over all measured cases without special needs. Gain over A 1.05-2.3x.

## Notes

- See the path `few-pages-of-a-file` if only a few known pages are needed.
- See the path `private-copy-of-a-file` if the bytes are changed in memory only.
- Measured on Windows with the file in the memory of the system; opening it is part of the time. The buffer of B and C was there already; a new one for each file costs more.
- With pieces, a record can be cut by the end of the buffer: move its first part to the front before the next piece is read.
- If another program makes a mapped file shorter, reading it stops the program with a fault.
