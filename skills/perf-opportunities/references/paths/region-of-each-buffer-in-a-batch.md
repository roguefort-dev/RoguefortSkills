# Region of each buffer in a batch

Problem: For each address of a list, find which of 2 to 64 separate memory regions holds it, such as the key of a buffer for a device.

Search words: mr, lkey, interval, last hit, page table

## Versions

- **A**: the regions are tested from the front, start and end
- **B** `haproxy-080`: the region of the last address is tested first, then all from the front
- **C**: the starts are sorted; the place is found by halving without a branch, then the end is tested
- **D**: a table with a byte for each 2 MB of the address space gives the number of the region. Not if regions do not begin and end at multiples of 2 MB, or lie scattered over a wide address space.

## Go straight to

- order: about 256 addresses in a row lie in the same region: **B** (`haproxy-080`). Gain over A 1.27-9.4x, C 1.74-7.8x, D 0.95-1.53x.
- order: neighbours often lie in different regions: **D**. Gain over A 1.56-29x, B 1.41-29x, C 1.14-8.2x.
  - If regions do not begin and end at multiples of 2 MB, or lie scattered over a wide address space: **C**. Gain over A 1.23-3.8x, B 1.16-3.7x.
- Anything else: **B** (`haproxy-080`), the best over all measured cases without special needs. Gain over A 0.89-9.4x. Slower than A in "2 regions, each from any region" (compiled for plain x86-64).

## Notes

- See the path `range-that-holds-an-address` if there are many ranges, one directly behind the other.
- See the path `number-in-a-short-table-of-ranges` if small numbers are looked up in a short table.
- The regions must not overlap: with overlapping ones A gives the first in the list, B, C and D can give another. B and C need at least one region.
- The table of D needs a mark for "no region" and a test for addresses behind its end; a byte is enough for 255 regions. Make it anew when regions change.
- The memory of the last hit belongs to one thread and must be dropped when its region goes away.
