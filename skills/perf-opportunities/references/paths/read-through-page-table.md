# Read through page table

Problem: Read a byte at an address of an emulated machine: find its page in a table, then read from memory or call a handler.

Search words: page table, memory map, emulation, mmio

## Versions

- **A**: each entry holds a base, a mask and the number of a handler; the address is masked and added to the base
- **B** `snes9x-107`: each entry is one word: the address of the page, or a small number for a handler; the offset in the page is masked
- **C** `duckstation-134`: the entry holds the base minus the start of its page, so that the whole address is added without a mask; the handler has a field of its own
- **D** `flycast-208`: the low bits of the entry hold the number of offset bits, from which the mask is made; without an address above them they are the number of a handler
- **E** `pcsx2-283`: one word with the base minus the start of the page; the whole address is added, and a sum below zero means a handler

## Go straight to

- size: any: **E** (`pcsx2-283`). Gain over A 1.02-1.54x, B 0.93-1.16x, C 1.00-1.36x, D 1.02-1.56x.

## Notes

- See the path `handler-for-address` if there is no table of pages yet; the handler is searched in a list of ranges.
- If each address depends on the byte that was just read, the versions differ less. B and E are close in most cases, and B was a little ahead there with few pages: take the one whose limit fits.
- Measured with pages of 4 KB; up to one page in five had a handler. If the pages have different sizes, only A and D as they are can serve them.
- B needs a limit below which no page of memory lies. E needs the emulated memory above the largest emulated address and below the middle of the address space, or the sign is wrong.
