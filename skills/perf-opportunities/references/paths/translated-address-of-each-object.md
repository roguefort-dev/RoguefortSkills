# Translated address of each object

Problem: A device needs the physical address of each of many objects, which only the system knows; calls to the system are counted in a model.

Search words: dma, page table, pagemap, iova, system call

## Versions

- **A**: the file with the page table is opened, read and closed for each object
- **B**: the file stays open; one read for each object
- **C**: the answer for the last page is kept
- **D** `postgresql-183`: a table keeps the answer for each page that was asked for
- **E**: one read brings the answers for all pages of the memory into an array. Not if the program does not know the whole range of its pages at the start.
- **F** `dpdk-135`: the system is asked once for each piece of memory without a gap; the piece keeps the difference between both addresses, and every object of it adds that. Not if an object cannot tell the piece of memory in which it lies.

## Go straight to

- size: pages of 4 KB that lie anywhere (fewest for 1,000 objects): **E**. Gain over A 400000x, B 100000x, C 15440-100000x, D 15440x, F 15440x.
  - If the program does not know the whole range of its pages at the start: **D** (`postgresql-183`). Gain over A 26x, B 6.5x, C 1.00-6.5x, F 1.00x.
- size: pages of 2 MB that lie anywhere (fewest for 1,000 objects): **E**. Gain over A 400000x, B 100000x, C 27-96210x, D 27x, F 27x.
  - If the program does not know the whole range of its pages at the start: **D** (`postgresql-183`). Gain over A 14815x, B 3704x, C 1.00-3563x, F 1.00x.
- size: large memory that is known to be one piece without a gap (fewest for 1,000 objects): **E**. Gain over A 400000x, B 100000x, C 27-96340x, D 27x, F 1.00x.
  - If the program does not know the whole range of its pages at the start: **F** (`dpdk-135`). Gain over A 400000x, B 100000x, C 27-96340x, D 27x.
    - If an object cannot tell the piece of memory in which it lies: **D** (`postgresql-183`). Gain over A 14815x, B 3704x, C 1.00-3568x.

## Notes

- Counted in a model, no time was measured: opening, seeking, reading and closing count as one call each.
- All kept answers are right only while the system moves no page: lock the memory in place first, and drop the answers when memory is given back.
- F keeps 8 bytes for a piece, D and E keep something for every page. For pages of 4 KB at any place a piece is one page.
- Where a page or piece ends inside an object, the object has two addresses: place objects so that this does not happen.
