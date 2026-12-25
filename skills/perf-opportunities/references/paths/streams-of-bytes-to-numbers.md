# Streams of bytes to numbers

Problem: Join streams of bytes to numbers again: byte k of each number comes from stream k.

Search words: byte stream split, transpose, interleave, unpack

## Versions

- **A**: number after number, one byte from each stream
- **B**: stream after stream, each writes one byte of every number
- **C** `meshopt-073`: blocks of 32 numbers; in each block one stream after the other
- **D** `cmsisdsp-039`: squares of 8 x 8 bytes are turned with shifts and masks in eight words
- **E** `meshopt-073`: 16 bytes of each stream are loaded into vector registers and woven until whole numbers stand there

## Go straight to

- size: numbers of 4 bytes: **A**. Gain over B 5.6-20x, C 1.48-11x, E 0.63-1.18x. Slower than E in "join 1000 numbers of 4 bytes" (compiled with AVX-512).
- size: numbers of 8 or 16 bytes: **E** (`meshopt-073`). Gain over A 0.86-13x, B 4.1-17x, C 1.75-7.6x, D 2.4-7.3x. Slower than A in "join 2097152 numbers of 8 bytes" (compiled with AVX-512).
- Anything else: **E** (`meshopt-073`), the best over all measured cases without special needs. Gain over A 0.85-13x. Slower than A in "join 4194304 numbers of 4 bytes" (compiled with AVX-512).

## Notes

- See the path `bytes-of-numbers-in-streams` for the way there.
- D needs numbers whose size is a multiple of 8 bytes or a loop for the rest, E a size that is a power of two.
