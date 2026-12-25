# Bytes of numbers in streams

Problem: Put the first bytes of all numbers into one stream, the second bytes into the next one and so on, as a step before packing.

Search words: byte shuffle, byte stream split, transpose, float

## Versions

- **A**: number after number, each byte goes to its stream
- **B**: stream after stream, each reads one byte of every number
- **C** `meshopt-073`: blocks of 32 numbers; in each block one stream after the other
- **D** `meshopt-073`: the same with blocks of 128 numbers
- **E** `fftw-029`: 256 numbers go into a small buffer of streams first, then each piece is copied to its stream
- **F** `cmsisdsp-039`: squares of 8 x 8 bytes are turned with shifts and masks in eight words
- **G** `meshopt-073`: 16 numbers are loaded into vector registers and woven four times, then 16 bytes of each stream are stored

## Go straight to

- size: numbers of 4 or 8 bytes:
  - Compiled for plain x86-64: **G** (`meshopt-073`). Gain over A 5.0-14x, B 4.9-15x, C 2.7-7.9x, D 4.5-13x, E 3.8-11x, F 1.13-1.45x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.26-3.3x, C 1.12-2.3x, D 2.2-7.4x, E 0.87-2.9x, F 1.14-2.5x, G 0.99-1.68x. Slower than E in "split 4194304 numbers of 4 bytes" (compiled with AVX-512).
- size: numbers of 16 bytes: **G** (`meshopt-073`). Gain over A 1.72-8.4x, B 1.96-9.2x, C 0.77-5.7x, D 1.87-9.5x, E 1.70-8.0x, F 1.77-5.4x. Slower than C in "split 65536 numbers of 16 bytes" (compiled with AVX-512).
- Anything else: **G** (`meshopt-073`), the best over all measured cases without special needs. Gain over A 0.60-14x. Slower than A in "split 1000 numbers of 4 bytes" (compiled with AVX-512).

## Notes

- See the path `streams-of-bytes-to-numbers` for the way back.
- See the path `rotate-image-by-90-degrees` if whole pixels of a picture change rows and columns.
- The vectors are those that every x86-64 has. A few numbers at the end go one by one.
- F needs numbers whose size is a multiple of 8 bytes or a loop for the rest, G a size that is a power of two.
