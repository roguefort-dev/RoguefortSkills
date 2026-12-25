# Ends of a search in blocks

Problem: Search a byte in a text with vectors, and deal with the parts at both ends that do not fill a vector.

Search words: memchr, unaligned, alignment

## Versions

- **A**: byte by byte up to an aligned address, aligned blocks, then byte by byte
- **B**: byte by byte throughout
- **C**: blocks from the start at any address, the rest byte by byte
- **D** `cmsisdsp-025`: the last block reads behind the end, and its mask is cut. Not if no byte behind the end of the text may be read.
- **E** `cmsisdsp-025`: the rest is copied into a small buffer that is searched as one block
- **F** `ffmpeg-171` + `xxhash-005`: the last block is moved back so that it ends with the text; short texts take two overlapping words
- **G** `memchr-022` + `xxhash-005`: a first and a last block overlap the aligned blocks in the middle
- **H** `libdeflate-036` + `memchr-022` + `ffmpeg-171` + `xxhash-005`: the same, but the middle is aligned only in long texts
- **I** `cmsisdsp-025`: a masked load for the last block. Needs AVX-512.

## Go straight to

- size: under 40 bytes, many of them under 16: **D** (`cmsisdsp-025`). Gain over A 1.75-6.2x, B 1.30-3.5x, C 1.38-3.7x, E 1.64-4.0x, F 1.17-2.7x, G 1.22-2.7x, H 1.23-2.9x, I 0.92-1.10x.
  - If no byte behind the end of the text may be read: **I** (`cmsisdsp-025`). Gain over A 1.65-6.3x, B 1.22-3.8x, C 1.27-4.0x, E 1.51-4.4x, F 1.07-2.8x, G 1.14-2.9x, H 1.13-3.0x.
    - On a processor without AVX-512: **F** (`ffmpeg-171` + `xxhash-005`). Gain over A 1.58-2.6x, B 1.16-1.88x, C 1.18-1.71x, E 1.41-1.89x, G 1.02-1.10x, H 1.03-1.05x.
- size: 16 to 100 bytes: **F** (`ffmpeg-171` + `xxhash-005`). Gain over A 2.8-4.1x, B 3.0-6.3x, C 1.02-1.95x, D 1.04-1.47x, E 1.11-2.2x, G 1.01-1.26x, H 1.01-1.05x, I 1.00-1.23x.
- size: about 200 to 2,000 bytes: **F** (`ffmpeg-171` + `xxhash-005`). Gain over A 1.23-1.40x, B 6.0-6.7x, C 1.13-1.21x, D 1.31-1.53x, E 1.17-1.27x, G 0.96-1.06x, H 0.97-1.09x, I 1.01-1.15x.
- size: about 20,000 bytes or more:
  - Compiled for plain x86-64: **E** (`cmsisdsp-025`). Gain over A 1.05x, B 7.9x, C 1.02x, D 1.63x, F 0.94x, G 1.00x, H 1.00x, I 1.03x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 7.6x, C 1.00x, D 1.56x, E 1.00x, F 1.00x, G 0.99x, H 0.98x, I 0.99x.
- Anything else: **F** (`ffmpeg-171` + `xxhash-005`), the best over all measured cases without special needs. Gain over A 1.00-4.1x.

## Notes

- See the path `last-bytes-of-a-vector-loop` if all bytes are tested, added up or copied.
- In long texts all versions with the plain block loop are level (A, C and E to I); differences up to 1.35x come from the place of the loop in the program. Take the simplest one.
