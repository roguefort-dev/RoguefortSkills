# Key of a tiny square

Problem: Make a key for each 2 x 2 square of 8-bit samples of a picture.

Search words: hash function, block matching, crc

## Versions

- **A**: a checksum of the four bytes with a table
- **B**: the same checksum with the instruction, one byte at a time. Not if the processor has no SSE4.2.
- **C**: four rounds of exclusive or and multiplication
- **D** `svtav1-009`: the four bytes side by side are the key
- **E** `svtav1-009`: the four bytes side by side, 16 squares at a time: the bytes of the four places are woven into one another with vector instructions

## Go straight to

- size: any: **E** (`svtav1-009`). Gain over A 31-35x, B 16-17x, C 1.68-13x, D 2.7-4.0x.

## Notes

- See the path `last-equal-tiny-square` for the search of equal squares with such a key.
- Only C can give two different squares the same key. A checksum of 32 bits over 4 bytes has no collisions.
- The keys of D and E are badly spread. Mix them before they choose a slot of a table.
- E needs only SSE2. Write it out: the compiler did not make this form from the loop of D.
- Not exactly the same result: within the value of the key; equal squares always get equal keys.
