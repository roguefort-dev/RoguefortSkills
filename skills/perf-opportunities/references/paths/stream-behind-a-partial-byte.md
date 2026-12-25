# Stream behind a partial byte

Problem: Append a row of bytes to a bit stream whose last byte is only partly used, lowest bit first.

Search words: bit writer, unaligned, memcpy, concatenate

## Versions

- **A**: byte by byte: each byte is shifted and split over two bytes of the output
- **B**: words of 64 bits; the bits that fall out of one word are kept in a register for the next
- **C** `libjxl-110`: words of 64 bits; the bits that fall out are read again from the input with an address that is not aligned
- **D** `highway-075`: 32 bytes at a time; the bits from the word before come from the register before. Needs AVX2.
- **E**: 32 bytes at a time; the bits from the word before come from a second load 8 bytes earlier. Needs AVX2.

## Go straight to

- size: about 40 bytes: **B**. Gain over A 2.7-2.9x, C 1.01-1.07x, D 0.99-1.00x, E 2.3-2.4x.
- size: 300 bytes to 4 KB: **D** (`highway-075`). Gain over A 12-25x, B 1.64-2.8x, C 1.03-1.33x, E 1.04-1.09x.
  - On a processor without AVX2: **C** (`libjxl-110`). Gain over A 9.8-18x, B 1.49-2.1x.
- Anything else: **C** (`libjxl-110`), the best over all measured cases without special needs. Gain over A 2.5-24x.

## Notes

- See the path `residuals-into-a-bit-stream` if many short codes are written instead of a row of bytes.
- C needs at least 16 bytes of input, D 32 and E 48. Shorter rows take the way of B or A.
- With 1 MB B to E were all far ahead of A; which of them is the best was not settled.
- Test first whether the stream ends on a full byte: then one block copy (`ffmpeg-260`) does the job and was far ahead of byte by byte.
- Not for streams that put the highest bit first; these need the bytes of each word turned.
