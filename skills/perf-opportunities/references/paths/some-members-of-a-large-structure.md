# Some members of a large structure

Problem: A loop needs some or all members of structures of 32 to 512 bytes that lie in a buffer.

Search words: soa, aos, partial load, cache line

## Versions

- **A**: each structure is copied into a local variable, then its members are used
- **B** `seastar-034`: only the members that are used are read, each at its own place
- **C**: each member has an array of its own. Needs a storage order of its own.

## Go straight to

- use: all members: **B** (`seastar-034`). Gain over A 1.05-2.5x.
- use: the first and the last member; size: all structures fit into the first cache: **B** (`seastar-034`). Gain over A 1.16-7.4x, C 1.00-1.01x.
- use: the first and the last member; size: far more than the caches; shape: structures of 32 bytes; order: random: **B** (`seastar-034`). Gain over A 1.30-1.74x, C 1.73-2.1x.
- use: the first and the last member; size: far more than the caches; shape: structures of 32 bytes; order: one after the other: **C**. Gain over A 1.31-1.36x, B 1.13-1.16x.
  - If the storage order is given: **B** (`seastar-034`). Gain over A 1.15-1.17x.
- use: the first and the last member; size: far more than the caches; shape: structures of 128 bytes or more: **C**. Gain over A 2.6-34x, B 1.97-9.5x.
  - If the storage order is given: **B** (`seastar-034`). Gain over A 0.92-4.7x.
- Anything else: **B** (`seastar-034`), the best over all measured cases without special needs. Gain over A 0.92-7.4x.

## Notes

- See the path `table-copied-for-a-few-reads` if the buffer holds a table of plain numbers.
- The copy was forced to happen here. A compiler often drops a copy that nobody else can see, so look at the machine code first.
- Nobody may write to the buffer during the loop, or the versions see different values.
