# Neighbour tests between blocks

Problem: Find all places where a byte of one class follows a byte of another class, in blocks of vector width.

Search words: shifted, classify, pair, lookahead, pshufb

## Versions

- **A**: byte after byte; the class of the last byte is carried along
- **B** `croaring-067`: a second load, one byte earlier, gives the byte before each place
- **C** `simdjson-047`: the classes become bits; the last bit of a block is carried to the next one
- **D** `simdjson-047`: the last bytes of the block before are shifted in from a register
- **E** `simdutf-061`: the bits of 64 places are gathered in one word first

## Go straight to

- shape: few hits; use: each class is one byte value: **B** (`croaring-067`). Gain over A 5.4-10x, C 1.20-1.87x, D 1.04-1.34x, E 1.18-3.5x.
- shape: few hits; use: a class of several byte values: **B** (`croaring-067`). Gain over A 3.5-9.1x, C 0.95-1.20x, D 0.95-1.16x, E 0.93-2.4x.
- shape: a hit at many places: **E** (`simdutf-061`). Gain over A 9.4-12x, B 1.89-2.1x, C 1.85-2.0x, D 1.98-2.3x.
- Anything else: **B** (`croaring-067`), the best over all measured cases without special needs. Gain over A 3.5-10x.

## Notes

- The very first byte has no byte before it: begin the second load at the second place, or carry in a zero.
- Take care with the rest at the end that does not fill a block.
- A class of several byte values is tested with two small tables and a shuffle of bytes (SSSE3 on x86).
