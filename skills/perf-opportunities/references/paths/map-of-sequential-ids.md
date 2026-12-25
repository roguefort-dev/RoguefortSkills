# Map of sequential ids

Problem: Map ids that are handed out in rising order to their data: insert, look up, remove.

Search words: sliding window, sequence, open addressing, modulo

## Versions

- **A**: a general hash map
- **B**: an ordered map
- **C**: a node for each entry, chained from buckets by the id modulo their number
- **D** `libuv-004`: 256 buckets by modulo; each is a list of arrays of 16 entries, the first ones in one static block
- **E** `envoy-001`: one array with open addressing and a multiplication as hash
- **F** `curl-015`: an array indexed by the low bits of the id; it doubles when two living ids meet. Not if one id may live on while very many newer ones come and go. Takes more memory.

## Go straight to

- size: up to a few hundred living ids: **F** (`curl-015`). Gain over A 2.5-2.9x, B 3.3-19x, C 3.5-6.2x, D 0.98-2.9x, E 1.21-3.0x.
  - If one id may live on while very many newer ones come and go: **D** (`libuv-004`). Gain over A 1.01-2.5x, B 2.9-14x, C 2.1-4.8x, E 1.02-1.60x.
- size: thousands of living ids or more: **F** (`curl-015`). Gain over A 1.70-2.6x, B 9.8-26x, C 5.0-7.0x, D 4.7-7.9x, E 1.48-2.5x.
  - If one id may live on while very many newer ones come and go: **E** (`envoy-001`). Gain over A 1.04-1.72x, B 5.3-13x, C 2.8-3.5x, D 3.1-3.2x.
- Anything else: **E** (`envoy-001`), the best over all measured cases without special needs. Gain over A 0.97-2.2x.

## Notes

- The array has room for the distance between the oldest and the newest living id. A single old id can make it very large.
- One id marks an empty place and must not be handed out. Start again at small ids only when no old one is alive.
- Each id is inserted once. If a living id is inserted again, F doubles its array without end.
