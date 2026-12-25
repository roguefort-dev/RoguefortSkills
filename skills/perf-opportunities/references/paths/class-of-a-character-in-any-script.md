# Class of a character in any script

Problem: Find the class of a character (letter, mark, digit, sign) for any code point.

Search words: general category, two-stage table, unicode

## Versions

- **A**: binary search in the sorted list of all ranges
- **B** `sqlite-111`: a table for ASCII, binary search for the rest
- **C** `duckdb-094`: the range of the character before is tried first, then binary search
- **D**: one byte for every code point (over 1 MB). Takes more memory.
- **E** `harfbuzz-081`: a table of block numbers and one of blocks of 256; equal blocks are stored once
- **F** `harfbuzz-081`: the same with blocks of 128
- **G** `harfbuzz-081`: three tables, blocks of 16, for the least memory
- **H** `harfbuzz-081` + `sqlite-111`: the three tables, and an own one for ASCII

## Go straight to

- shape: English text: **B** (`sqlite-111`). Gain over A 16-21x, C 11-13x, D 0.94-1.00x, E 1.47-1.54x, F 1.46-1.54x, G 2.0-2.4x, H 0.99-1.01x.
- shape: text in another script, or in several: **D**. Gain over A 13-28x, B 15-20x, C 4.2-28x, E 1.49-1.56x, F 1.35-1.56x, G 1.96-2.4x, H 2.4-6.3x.
  - If memory is tight: **F** (`harfbuzz-081`). Gain over A 8.7-18x, B 9.7-13x, C 2.8-18x, E 0.99-1.10x, G 1.38-1.57x, H 1.61-4.1x.
- shape: any code points: **F** (`harfbuzz-081`). Gain over A 12-13x, B 12-14x, C 7.3-8.8x, D 0.95-1.18x, E 0.98-1.03x, G 1.35-1.55x, H 1.58-1.83x.
- Anything else: **F** (`harfbuzz-081`), the best over all measured cases without special needs. Gain over A 8.7-18x.

## Notes

- See the path `rare-16-bit-characters-of-any-script` if a few characters are searched in a text where they are rare.
- The tables are made by a generator from the list of ranges; test all code points against the list.
- A number above 0x10FFFF must be caught before the look-up.
- The table with a byte for each code point was alone in the caches here; beside other data it loses more.
