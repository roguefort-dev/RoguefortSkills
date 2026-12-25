# Codes of up to 12 bits

Problem: Read codes of 1 to 12 bits, whose widths are known, from a stream with the lowest bit first.

Search words: bit reader, unpack, unaligned, refill, bit stream

## Versions

- **A**: for each code as many bytes as it reaches into, with a test for each
- **B** `ffmpeg-257`: three bytes for each code if they are there, else as A
- **C** `haproxy-087`: three bytes for each code without a test, with spare bytes behind the data. Not if the bytes behind the end of the data must not be read.
- **D** `ffmpeg-257`: one number for the bit position; for each code one load of 4 bytes at that place, shift and mask. Not if the bytes behind the end of the data must not be read.
- **E** `zlibng-060`: a word of 64 bits, filled up with one load before each code. Not if the bytes behind the end of the data must not be read.
- **F** `zstd-114`: a word of 64 bits, filled up once for four codes with one test
- **G** `libdeflate-077`: bytes are added one by one; behind the end zeros are added and counted, with one test at the end

## Go straight to

- size: any: **F** (`zstd-114`). Gain over A 1.44-5.9x, B 1.24-1.91x, C 1.12-1.57x, D 0.86-1.00x, E 1.20-1.71x, G 1.32-4.7x. Slower than D in "9 to 12, 100 codes" (compiled with AVX-512).

## Notes

- See the path `codes-of-zeros-and-low-bits-read` if the length of a code shows only in its bits.
- If the data can end too early, add up the widths first: C, D and E would read past the spare bytes. A, B and F stop at the end of the data, G reports it at the end.
- The load of 4 bytes takes widths up to 25 bits, the four codes of F up to 14 bits each.
