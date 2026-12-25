# Rare 16 bit characters of any script

Problem: Find the characters of a small set, which may come from any script, in 16-bit text where they are rare.

Search words: strpbrk, bloom, unicode, utf-16

## Versions

- **A**: each character is compared with the list of the set
- **B**: binary search in the sorted list
- **C** `harfbuzz-081`: a table for the upper byte gives the number of a block with a byte for each lower byte; equal blocks are stored once
- **D** `mgba-197`: a map of 256 bits for the low and the high byte rejects most characters; the list decides the rest
- **E** `mgba-197` + `vectorscan-065`: the same map in two tables of 16 bytes, for 16 characters at a time; the list decides the rest. Not on a processor without SSSE3.
- **F** `mgba-197` + `vectorscan-065`: the same, but one bit for each of the 65,536 values decides the rest. Not on a processor without SSSE3.
- **G** `v8-087`: blocks of 8 characters that are all ASCII are skipped; else one bit for each of the 65,536 values. Not if a character of the set is ASCII.
- **H** `duckdb-105`: if the whole text is ASCII, nothing is searched; else one bit for each of the 65,536 values. Not if a character of the set is ASCII.
- **I** `dolphin-286`: one bit for each of the 65,536 values (8 KB), without anything before it

## Go straight to

- shape: ASCII text; size: 5 characters in the set: **H** (`duckdb-105`). Gain over A 12-87x, B 14-101x, C 8.0-54x, D 7.0-40x, E 3.7-5.7x, F 3.7-5.7x, G 1.92-4.1x, I 6.4-54x.
  - If a character of the set is ASCII: **F** (`mgba-197` + `vectorscan-065`). Gain over A 2.9-15x, B 3.5-18x, C 2.0-9.5x, D 1.65-7.1x, E 1.00-1.13x, I 1.54-9.5x.
    - On a processor without SSSE3: **D** (`mgba-197`). Gain over A 1.74-2.2x, B 2.0-2.6x, C 1.15-1.33x, I 0.91-1.33x.
- shape: ASCII text, 1,000 characters or more; size: about 20 characters in the set: **H** (`duckdb-105`). Gain over A 159-286x, B 96-169x, C 30-53x, D 80-141x, E 40-67x, F 12-39x, G 1.85-4.1x, I 30-53x.
  - If a character of the set is ASCII: **F** (`mgba-197` + `vectorscan-065`). Gain over A 7.2-13x, B 4.3-8.1x, C 1.35-2.5x, D 3.6-6.7x, E 1.73-3.4x, I 1.35-2.5x.
    - On a processor without SSSE3: **I** (`dolphin-286`). Gain over A 5.4x, B 3.2x, C 1.00-1.01x, D 2.7x.
- shape: ASCII text; size: about 200 characters in the set, or about 20 and texts of only 30 characters: **H** (`duckdb-105`). Gain over A 30-212x, B 23-275x, C 8.0-53x, D 21-314x, E 18-197x, F 14-63x, G 1.99-4.1x, I 6.4-53x.
  - If a character of the set is ASCII: **I** (`dolphin-286`). Gain over A 4.0-7.0x, B 3.7-6.1x, C 1.00-1.31x, D 3.3-9.0x, E 2.7-8.1x, F 1.20-5.9x.
- shape: text in other scripts; size: 5 characters in the set: **F** (`mgba-197` + `vectorscan-065`). Gain over A 3.6-17x, B 3.2-15x, C 1.85-8.2x, D 1.63-6.9x, E 0.93-1.18x, G 1.78-13x, H 1.44-8.3x, I 1.38-8.2x.
  - On a processor without SSSE3: **D** (`mgba-197`). Gain over A 2.1-2.7x, B 1.89-2.3x, C 1.07-1.20x, G 1.10-1.84x, H 0.89-1.24x, I 0.85-1.19x. Slower than H in "5 members, Cyrillic, 30 units" (compiled for plain x86-64), I in "5 members, Cyrillic, 30 units" (compiled with AVX-512).
- shape: text in other scripts, 1,000 characters or more; size: about 20 characters in the set: **F** (`mgba-197` + `vectorscan-065`). Gain over A 7.9-14x, B 4.2-7.4x, C 1.31-2.3x, D 4.0-7.7x, E 1.97-3.9x, G 1.52-3.4x, H 1.37-2.3x, I 1.31-2.3x.
  - On a processor without SSSE3: **I** (`dolphin-286`). Gain over A 6.0-7.1x, B 3.2x, C 1.00-1.01x, D 2.9-3.3x, G 1.14-1.57x, H 1.02-1.05x.
- shape: text in other scripts; size: about 200 characters in the set, or about 20 and texts of only 30 characters: **I** (`dolphin-286`). Gain over A 4.1-8.9x, B 3.6-6.1x, C 1.01-1.32x, D 3.7-8.9x, E 2.9-8.5x, F 1.24-6.0x, G 1.15-1.88x, H 1.02-1.05x.
- Anything else: **I** (`dolphin-286`), the best over all measured cases without special needs. Gain over A 1.62-8.9x.

## Notes

- See the path `class-of-a-character-in-any-script` if every character needs its class.
- See the path `first-byte-of-a-class` if the text has bytes, not 16-bit characters.
- The table with shared blocks takes 1 to 2.3 KB for sets of 5 and 20 characters and 29 KB for 200; the one with a bit for each value always 8 KB.
