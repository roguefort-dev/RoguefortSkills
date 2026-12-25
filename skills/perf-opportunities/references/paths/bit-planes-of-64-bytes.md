# Bit planes of 64 bytes

Problem: Turn blocks of 64 bytes into 8 planes of 64 bits.

Search words: bit matrix, transpose, bitslice, movemask

## Versions

- **A**: three loops that move each bit on its own
- **B** `libsodium-065`: 12 exchanges, each of bits between two of the eight words
- **C** `libsodium-065`: for each lane 8 bytes are collected into a word, turned by three exchanges and spread over the planes
- **D** `simdjson-067`: an instruction that collects the top bit of 16 bytes, four times for each plane, with a shift between the planes. Needs a storage order of its own.

## Go straight to

- use: one way only: **B** (`libsodium-065`). Gain over A 8.7-15x, C 3.7-7.3x, D 1.77-3.3x.
- use: into planes, a calculation on them, and back: **B** (`libsodium-065`). Gain over A 7.0-12x, C 3.9-6.1x.
- Anything else: **B** (`libsodium-065`), the best over all measured cases without special needs. Gain over A 7.0-15x.

## Notes

- See the path `bit-planes-of-eight-bytes` if there are only 8 bytes.
- All planes must have the same order of bits: D cannot be mixed with the others.
- Not exactly the same result: within the order of the bits in a plane: D has byte 8 w + i at bit 8 w + i, the others at bit 8 i + w.
