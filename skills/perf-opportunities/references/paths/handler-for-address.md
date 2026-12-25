# Handler for address

Problem: Find for each address of an emulated machine the memory or the device that belongs to it, and read there.

Search words: memory map, page table, mmio, emulation

## Versions

- **A**: a list of ranges is searched from the front, and the handler of the hit is called
- **B**: the ranges are a chain of comparisons in the code, the usual one first. Not if the ranges are known only at run time.
- **C** `ares-019`: a table with the number of the handler and the offset for every single address. Takes more memory.
- **D** `duckstation-133`: a table with a function pointer for each page of 4 KB
- **E** `duckstation-339`: the same table in two levels; empty parts of the address space share one
- **F** `snes9x-107`: a table with one entry for each page: the address of the memory, or a small number that names a device

## Go straight to

- order: most reads go to one or two small ranges, the first ones in the chain: **B**. Gain over A 3.5-4.9x, C 2.1-7.1x, D 3.0-9.1x, E 3.5-11x, F 1.13-1.21x.
  - If the ranges are known only at run time: **F** (`snes9x-107`). Gain over A 3.1-4.1x, C 1.85-6.2x, D 2.7-7.9x, E 3.1-9.1x.
- order: reads run through a large memory, or go anywhere: **F** (`snes9x-107`). Gain over A 1.52-10x, B 0.93-1.77x, C 1.14-3.1x, D 1.08-4.4x, E 1.28-4.9x.
- Anything else: **F** (`snes9x-107`), the best over all measured cases without special needs. Gain over A 1.52-10x.

## Notes

- See the path `few-addresses-that-have-a-handler` if only a few single addresses have a handler and all others are plain memory.
- See the path `read-through-page-table` if a table of pages exists, and only the steps of one look-up are to be fewer.
- See the path `transfer-to-memory-or-a-register` if a whole block goes to one address.
- D, E and F are right only if every range begins and ends at the border of a page. A page that is shared needs a handler that looks closer.
- An access of several bytes that crosses the border of a page must be split in D, E and F.
- Addresses above the end of the table must be cut off or tested first in C to F.
- If the machine moves its ranges at run time, the entries of the table have to be written again.
- In B each test before the hit costs time even if the branch is always foreseen. Put the tests for ranges that are seldom used into a function of their own.
