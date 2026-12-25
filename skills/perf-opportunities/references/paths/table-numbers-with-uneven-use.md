# Table numbers with uneven use

Problem: Write references to the entries of a table as numbers with seven bits in each byte.

Search words: varint, leb128, code size, sort by frequency, serialize

## Versions

- **A**: the entries are numbered in the order of their first use
- **B** `mold-098`: the uses are counted first, and the entries are numbered by falling use
- **C** `filament-136` + `mold-098`: numbered by falling use; the first byte of each number goes to one stream, further bytes to a second one, and the reader takes 16 first bytes at a time

## Go straight to

- use: as few bytes as possible; size: more than 128 entries; shape: a few are used very often (fewest bytes per reference): **B** (`mold-098`). Gain over A 1.11x, C 1.00x.
- use: as few bytes as possible; size: up to 128 entries, or all entries used alike (fewest bytes per reference): **A**. Gain over B 0.99-1.00x, C 0.99-1.00x.
- use: time to read; size: up to 128 entries:
  - Compiled for plain x86-64: **A**. Gain over B 0.99x, C 1.11x.
  - Compiled with AVX-512 allowed: **C** (`filament-136` + `mold-098`). Gain over A 1.26x, B 1.26x.
- use: time to read; size: more than 128 entries: **A**. Gain over B 1.01-1.07x, C 1.04-1.33x.
- use: time to number and write: **A**. Gain over B 1.00-1.13x, C 0.99-1.14x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- B and C need all references before the first one is written.
- Up to 128 entries every number takes one byte in any order.
- Not exactly the same result: within the order of the entries in the table: a reader gets the same list, from other bytes.
