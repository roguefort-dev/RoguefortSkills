# Unmask payload

Problem: Take the repeated mask of 4 bytes off the payload of a frame (WebSocket).

Search words: xor, unaligned, word

## Versions

- **A**: one byte after the other, with the mask byte i and 3
- **B** `ffmpeg-130`: 8 bytes at a time with the mask doubled, the rest byte by byte
- **C** `ffmpeg-130`: 8 bytes at a time, then one step each of 4, 2 and 1 bytes for what is left
- **D**: 16 bytes at a time, then one word of 8, then bytes
- **E** `ffmpeg-142`: 64 bytes at a time are loaded into a local array, changed there and stored; then words, then bytes. Not if the language has no means to keep the compiler from joining several blocks of 64 bytes.
- **F** `uws-016`: whole words up to and beyond the end, written 4 or 8 bytes further to the front, over the header. Not if the payload must stay where it is, or the 8 bytes behind it may not be read.
- **G** `ffmpeg-130`: the mask is tested for 0 first; if it is not, as B

## Go straight to

- size: 1 to 12 bytes: **F** (`uws-016`). Gain over A 1.50-2.6x, B 1.62-3.0x, C 1.63-2.8x, D 1.52-2.8x, E 1.63-3.0x, G 1.63-3.0x.
  - If the payload must stay where it is, or the 8 bytes behind it may not be read: **A**. Gain over B 1.08-1.14x, C 1.04-1.08x, D 1.01-1.09x, E 1.08-1.14x, G 1.07-1.15x.
- size: 20 to 60 bytes: **F** (`uws-016`). Gain over A 1.43-2.8x, B 1.25-1.61x, C 1.25-1.67x, D 1.17-1.44x, E 1.41-1.84x, G 1.25-1.73x.
  - If the payload must stay where it is, or the 8 bytes behind it may not be read: **D**. Gain over A 1.03-2.4x, B 1.00-1.12x, C 0.98-1.16x, E 1.01-1.28x, G 0.98-1.20x.
- size: 125 bytes:
  - Compiled for plain x86-64: **D**. Gain over A 4.7x, B 1.31-1.32x, C 1.00-1.03x, E 1.15-1.17x, F 1.59-1.60x, G 1.31x.
  - Compiled with AVX-512 allowed: **F** (`uws-016`). Gain over A 5.1-7.0x, B 2.1-2.9x, C 1.83-2.6x, D 1.37-1.88x, E 1.64-2.2x, G 2.0-2.8x.
    - If the payload must stay where it is, or the 8 bytes behind it may not be read: **D**. Gain over A 3.7x, B 1.52-1.53x, C 1.33-1.36x, E 1.18-1.19x, G 1.48-1.50x.
- size: 1,000 bytes to 1 MB: **C** (`ffmpeg-130`). Gain over A 7.5-16x, B 0.98-1.04x, D 0.98-1.72x, E 0.88-1.04x, F 0.88-1.01x, G 0.97-1.04x. Slower than E in "1000 to 1800 bytes, 256 KB of frames, ns per frame" (compiled for plain x86-64), F in "1000 to 1800 bytes, 8192 KB of frames, ns per frame" (compiled for plain x86-64).
- hits: the mask is 0 in every frame or nearly every one: **G** (`ffmpeg-130`). Gain over A 4.4-1332x, B 2.7-132x, C 2.7-130x, D 2.5-138x, E 3.0-125x, F 1.70-128x.
- Anything else: **G** (`ffmpeg-130`), the best over all measured cases without special needs. Gain over A 0.87-1332x. Slower than A in "1 to 12 bytes, 256 KB of frames, ns per frame" (compiled for plain x86-64).

## Notes

- From 1,000 bytes on B, C, E, F and G lie within about a fifth of each other, and their order is not the same in both builds.
- F: the header is lost, the payload begins 4 or 8 bytes earlier afterwards, and the buffer needs 8 bytes behind the last frame.
- In E an empty piece of assembly stands between two blocks. The test for a mask of 0 can stand in front of any version; it cost something only with frames of 20 to 60 bytes.
- Moving the payload to the exact start of the header, in blocks as in E, was not faster than F.
