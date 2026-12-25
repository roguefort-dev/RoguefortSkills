# Entries of different length

Problem: Find the entry for a key in a sorted block of entries that have different lengths.

Search words: slotted page, restart point, prefix compression

## Versions

- **A**: the entries are read one after the other from the first one on
- **B** `scylladb-007`: a table behind the entries holds the start of each one, for a binary search
- **C** `kafka-075`: the start of every 16th entry is kept for a binary search, and the rest of the way is read
- **D** `rocksdb-059`: the part that an entry shares with the one before is left out, and every 16th entry is whole
- **E** `pebble-047` + `scylladb-007`: eight bytes of the key stand beside each start

## Go straight to

- size: up to 64 entries; use: another entry each time: **E** (`pebble-047` + `scylladb-007`). Gain over A 0.99-1.48x, B 1.17-1.27x, C 1.57-1.82x, D 1.78-2.0x.
- size: 1,000 entries or more; use: another entry each time: **C** (`kafka-075`). Gain over A 3.0-46x, B 1.07-1.22x, D 1.03-1.15x, E 1.06-1.29x.
- use: the same entry again and again: **B** (`scylladb-007`). Gain over A 1.22-13x, C 1.10-1.63x, D 1.62-3.4x, E 0.95-1.25x.
- Anything else: **B** (`scylladb-007`), the best over all measured cases without special needs. Gain over A 0.84-41x. Slower than A in "8 entries, another index each time" (compiled for plain x86-64).

## Notes

- The table of starts must be made again when an entry grows.
- E needs at least one entry in the block.
