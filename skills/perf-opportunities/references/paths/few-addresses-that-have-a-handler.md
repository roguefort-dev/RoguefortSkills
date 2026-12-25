# Few addresses that have a handler

Problem: Ask at every read whether its address has a handler (a patch, a watch, a device), when only a few addresses have one.

Search words: breakpoint, page table, watchpoint, bloom filter

## Versions

- **A**: a hash map from address to handler is asked at each read
- **B** `mesen2-049`: a table with one byte for each page of 4 KB says whether anything lies there; only then the map is asked
- **C** `dolphin-284`: a table with a place for each address; only blocks that hold a handler have memory of their own. Not if a table for all addresses cannot be reserved and given memory block by block.
- **D** `dolphin-284`: the same table in plain zeroed memory. Takes more memory.
- **E** `melonds-092`: a table of pages leads to a small array for each page that has a handler
- **F** `dolphin-116`: one bit for each address; only if it is set the map is asked. Takes more memory.

## Go straight to

- shape: handlers in few pages (up to 40 of 4,096); hits: at most one read of ten has a handler: **B** (`mesen2-049`). Gain over A 1.43-2.4x, C 0.96-1.89x, D 1.03-2.8x, E 1.12-1.35x, F 1.05-1.23x.
- shape: handlers in few pages (up to 40 of 4,096); hits: nearly all reads go to pages with a handler: **C** (`dolphin-284`). Gain over A 2.2-2.7x, B 2.4-3.0x, D 1.00-1.03x, E 1.29-1.54x, F 0.98-1.13x.
  - If a table for all addresses cannot be reserved and given memory block by block: **D** (`dolphin-284`). Gain over A 2.1-2.6x, B 2.3-3.0x, E 1.25-1.51x, F 0.98-1.11x.
    - If memory is tight: **E** (`melonds-092`). Gain over A 1.68-1.76x, B 1.85-1.96x.
- shape: handlers all over the addresses (2,000 in 16 million); order: random addresses: **F** (`dolphin-116`). Gain over A 1.09-1.38x, B 1.50-1.83x, C 1.70-2.6x, D 1.68-2.5x, E 2.1-4.0x.
  - If memory is tight: **A**. Gain over B 1.09-1.60x, C 1.37-2.1x, E 1.71-2.9x.
- Anything else: **B** (`mesen2-049`), the best over all measured cases without special needs. Gain over A 0.63-2.4x. Slower than A in "2,000 handlers anywhere, any addresses" (compiled with AVX-512).

## Notes

- See the path `handler-for-address` if every address belongs to some memory or device.
- See the path `translated-code-for-an-address` if nearly every address asked for has an entry, such as translated code.
- Measured with addresses of 24 bits: the table of C and D covers 32 MB of addresses, the bits of F take 2 MB, the byte table of B 4 KB.
- On Windows a page of D that is only read becomes real memory too, so the table can grow to its full size.
- All pages of the large tables were touched before the timing. The first read or write of a page costs more; that is not in the times.
- With handlers all over the addresses and reads at mostly rising addresses, B and F were nearly equal; the better one changed between the runs.
