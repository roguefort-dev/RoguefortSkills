# Owner of an entry

Problem: From the address of an entry in a table, read its value and a field of its owner; long runs of entries have the same owner.

Search words: pointer mask, slab, alignment, page

## Versions

- **A**: a word beside each entry names its owner
- **B** `jemalloc-033`: blocks of 8 words with the owner in the first one, found by clearing the low bits of the address. Needs a storage order of its own.
- **C** `jemalloc-033`: the same with blocks of 64 words. Needs a storage order of its own.
- **D** `nginx-039`: the upper 16 bits of an entry hold its distance to the front of its run, where the owner is named. Not if a value needs more than 48 bits. Needs a storage order of its own.
- **E** `nginx-039` + `postgresql-068`: the same, and the owner itself lies in front of its entries. Not if a value needs more than 48 bits. Needs a storage order of its own.
- **F**: the entries hold only their values; the owner is found by halving in a list of first entries

## Go straight to

- use: time counts; size: up to about 500 KB of entries; shape: an owner has only a few entries: **E** (`nginx-039` + `postgresql-068`). Gain over A 1.10-1.21x, B 1.08-1.20x, C 1.21-1.41x, D 1.24-1.43x, F 9.3-11x.
  - If a value needs more than 48 bits: **A**. Gain over B 0.98-0.99x, C 1.10-1.16x, F 7.6-10x.
- use: memory counts (fewest words an entry): **F**. Gain over A 1.80-1.99x, B 1.17-1.80x, C 1.31-13x, D 1.00-1.10x, E 1.00-1.10x.
- use: time counts; size: tens of MB of entries; shape: an owner has only a few entries: **A**. Gain over B 0.97x, C 1.36-1.38x, D 1.49-1.78x, E 1.17-1.20x, F 16-20x.
- use: time counts; shape: an owner has dozens of entries or more: **B** (`jemalloc-033`). Gain over A 1.07-1.12x, C 1.17-1.34x, D 1.45-2.0x, E 1.02-1.27x, F 6.5-11x.
  - If the storage order is given: **A**. Gain over F 5.8-9.4x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `values-of-all-entries` if a loop reads all values and does not need the owners.
- Blocks of 64 words waste most of their room if an owner has only a few entries.
- In D and E a run can have at most about 65,000 entries.
