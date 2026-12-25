# Private copy of a file

Problem: Load a file into memory that the program may change, without changing the file.

Search words: mmap, copy-on-write, private mapping, read, page fault

## Versions

- **A**: the file is read into new memory
- **B** `mgba-025`: the file is mapped privately: the system copies a page when it is written for the first time

## Go straight to

- use: about one page in a hundred is looked at and changed, the others are not touched: **B** (`mgba-025`). Gain over A 10-25x.
- use: the whole file is looked at, whatever number of pages is changed: **A**. Gain over B 1.28-2.5x.
- Anything else: **B** (`mgba-025`), the best over all measured cases without special needs. Gain over A 0.40-25x. Slower than A in "4 MB, a private copy, all of the pages changed" (compiled with AVX-512).

## Notes

- See the path `read-or-map-file` if nothing is changed.
- Measured on Windows with the file in the memory of the system. Opening the file and giving the memory back are part of the time.
- Pages of B that were not copied yet can still show later changes of the file by other programs, and a file made shorter ends in a fault.
