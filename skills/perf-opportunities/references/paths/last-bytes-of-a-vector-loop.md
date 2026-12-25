# Last bytes of a vector loop

Problem: A loop with vectors of 32 bytes over a text or a buffer leaves up to 31 bytes at the end.

Search words: remainder, masked load

## Versions

- **A**: a loop with one byte at a time for the rest
- **B**: the same loop, which stops at the first hit
- **C** `opus-094`: steps of 16, 8, 4, 2 and 1 bytes
- **D** `ffmpeg-171`: the last vector is moved back so that it ends at the last byte; texts below 32 bytes take two smaller steps that overlap, or steps of 16, 8, 4, 2 and 1
- **E** `ffmpeg-171`: the last vector is moved back, and a mask from a table clears the bytes that were seen before; texts below 32 bytes go through the cleared buffer
- **F**: the rest is copied into a cleared buffer of 32 bytes and goes through the vector code
- **G** `cmsisdsp-025`: the last step loads and stores with a mask for each byte. Needs AVX-512.

## Go straight to

- use: is any byte above 127, or another test with OR; size: up to 256 bytes; hits: none: **G** (`cmsisdsp-025`). Gain over A 4.5-12x, B 5.4-11x, D 1.00-2.1x, F 3.7-11x.
  - On a processor without AVX-512: **D** (`ffmpeg-171`). Gain over A 2.8-5.9x, B 3.4-7.3x, F 2.3-5.0x.
- use: a sum of all bytes, or another result that may not see a byte twice; size: up to 256 bytes: **G** (`cmsisdsp-025`). Gain over A 4.1-8.2x, E 1.01-8.7x, F 3.7-9.0x.
  - On a processor without AVX-512: **E** (`ffmpeg-171`). Gain over A 0.83-4.0x, F 0.88-4.2x. Slower than A in "bytes, sum, 1 to 32" (compiled for plain x86-64), F in "bytes, sum, 1 to 32" (compiled for plain x86-64).
- use: a changed copy into another buffer; size: 1 to 32 bytes: **G** (`cmsisdsp-025`). Gain over A 4.9-9.5x, C 6.0-11x, D 6.1-12x, F 5.6-10x.
  - On a processor without AVX-512: **A**. Gain over C 1.22x, D 1.24x, F 1.13x.
- use: a changed copy into another buffer; size: up to 256 bytes, many above 32: **G** (`cmsisdsp-025`). Gain over A 4.2-8.2x, C 4.9-9.6x, D 1.00-2.4x, F 5.0-9.1x.
  - On a processor without AVX-512: **D** (`ffmpeg-171`). Gain over A 2.2-4.4x, C 2.5-5.2x, F 2.6-5.1x.
- use: any of the three; size: thousands of bytes: **G** (`cmsisdsp-025`). Gain over A 1.03-1.75x, B 1.01-1.26x, C 1.11x, D 0.89-1.40x, E 0.89-0.93x, F 1.02-1.82x. Slower than D in "bytes, any above 127, 1000 to 5000" (compiled with AVX-512), E in "bytes, sum, 1000 to 5000" (compiled for plain x86-64).
  - On a processor without AVX-512: **A**. Gain over B 1.07x, C 0.92x, D 0.84-1.16x, E 0.86x, F 1.09-1.54x. Slower than D in "bytes, any above 127, 1000 to 5000" (compiled for plain x86-64), E in "bytes, sum, 1000 to 5000" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `vector-loop-tail` if the items are numbers of 32 bits.
- See the path `ends-of-a-search-in-blocks` if a byte is searched and the search can stop at the first hit.
- The length was another one in every call.
- The mask for single bytes needs AVX-512BW with VL, for the vectors of 32 bytes too.
- The moved vector must not read in front of the buffer: this is why short texts need a way of their own.
