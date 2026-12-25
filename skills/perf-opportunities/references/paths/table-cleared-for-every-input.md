# Table cleared for every input

Problem: A compressor (Snappy) uses a hash table of 32 KB with the last place of each word of four bytes; every input stands alone.

Search words: lz77, memset, epoch, match finder

## Versions

- **A**: the whole table is cleared for each input
- **B** `zstd-055` + `netty-095`: only a part of the table is used and cleared, as large as the input needs; its size comes from a bit scan
- **C** `zstd-055`: the same, but the size is found by doubling in a loop
- **D** `zstd-056`: the table is never cleared; the places count on over all inputs, and one before the start of this input is not valid
- **E** `zstd-056` + `lz4-018`: for inputs under a sixteenth of the table as D; a larger one gets a clean table and a loop without the test

## Go straight to

- size: up to about 1.5 KB: **C** (`zstd-055`). Gain over A 1.12-5.0x, B 0.98-1.02x, D 0.95-1.37x, E 0.94-1.41x.
- size: 6 to 64 KB; shape: text, records and other data that packs well: **A**. Gain over B 0.97-1.05x, C 0.96-1.04x, D 1.02-1.69x, E 0.99-1.03x.
- size: 6 to 64 KB; shape: random or packed bytes: **D** (`zstd-056`). Gain over A 1.13-1.86x, B 1.14-1.44x, C 1.15-1.45x, E 1.14-1.90x.
- use: the size of the output counts (fewest percent): **A**. Gain over B 1.00-1.01x, C 1.00-1.01x, D 1.00-1.05x, E 1.00-1.05x.
- Anything else: **C** (`zstd-055`), the best over all measured cases without special needs. Gain over A 0.96-5.0x.

## Notes

- See the path `codec-state-of-connections` if each of many connections has a compressor of its own.
- See the path `table-of-recent-positions` if the question is what a slot of the table holds.
- See the path `positions-indexed-after-a-match` if the time goes into entries for positions inside a match.
- D and E need places of 32 bits, so the same memory holds half as many of them.
- When the numbers of D and E run out, clear the table once and begin again.
- Not exactly the same result: within the size of the output; each output decodes to the same bytes.
