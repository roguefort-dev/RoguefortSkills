# Ids that carry a marker

Problem: Mark objects by id, ask for the mark, take it away, and visit all marked ones.

Search words: sparse set, visited set

## Versions

- **A**: a hash map from id to yes
- **B** `entt-049`: an index by id into a packed list of ids, and beside it a packed list with a value of 1 byte that says nothing
- **C** `entt-049`: the same with a value of 16 bytes
- **D** `entt-052`: the index and the packed list of ids, no values
- **E** `ares-071`: a hash map of 64-bit words, one bit for each id
- **F** `dolphin-286`: one bit for each possible id

## Go straight to

- use: mark, ask, take away: **F** (`dolphin-286`). Gain over A 6.8-31x, B 2.1-8.2x, C 2.2-8.5x, D 1.49-6.6x, E 3.6-16x.
- use: visit all marked ids: **D** (`entt-052`). Gain over A 1.98-5.9x, B 1.26-1.86x, C 1.34-2.0x, E 1.73-5.7x, F 1.23-23x.
- Anything else: **D** (`entt-052`), the best over all measured cases without special needs. Gain over A 1.98-13x.

## Notes

- See the path `few-records-for-many-numbers` if each marked id has a record.
- The visits come in another order in each version.
- The index of B, C and D is as long as the largest id, 4 bytes for each; F needs one bit for each.
- A visit in F passes the bits of all possible ids: it is far behind if 1% or fewer are marked. If 5% or more are, it is ahead of the hash maps and behind D.
