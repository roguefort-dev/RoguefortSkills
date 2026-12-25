# Last equal tiny square

Problem: Find for each 2 x 2 square of a picture the last place before it with the same square, through a hash table.

Search words: hash chain, block matching, crc, intra block copy

## Versions

- **A**: a checksum with a table is key and slot; no sample is compared again, because a checksum of 32 bits over 4 bytes has no collisions
- **B**: the same with the checksum instruction. Not if the processor has no SSE4.2.
- **C**: four rounds of exclusive or and multiplication, the slot from one more product; two squares can get one key, so the samples are compared again
- **D** `svtav1-009` + `zlibng-031`: the four bytes are the key, the slot comes from the high bits of a product; nothing is compared again
- **E** `svtav1-009`: the four bytes are the key, their low bits are the slot

## Go straight to

- shape: few different squares: **D** (`svtav1-009` + `zlibng-031`). Gain over A 1.84-1.89x, B 1.14-1.32x, C 1.69-1.72x, E 4.8x.
- shape: many different squares, or a drawing with even areas: **D** (`svtav1-009` + `zlibng-031`). Gain over A 1.34-1.54x, B 0.90-1.11x, C 1.24-1.37x, E 1.19-129x. Slower than B in "many different squares, last equal square: ns per square" (compiled for plain x86-64).
- Anything else: **D** (`svtav1-009` + `zlibng-031`), the best over all measured cases without special needs. Gain over A 1.34-1.89x.

## Notes

- See the path `key-of-a-tiny-square` if only the keys are needed.
- Never do what E does. With many different squares most of them fall into a few places of the table.
- The table needs more slots than the picture has different squares, or the search for a free slot never ends.
