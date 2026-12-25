# Chunks that end inside a character

Problem: Decode a stream of UTF-8 to 16-bit units, when the chunks can end inside a character.

Search words: ascii, transcode

## Versions

- **A** `haproxy-163`: a chunk that begins and ends between characters goes to the fast decoder, any other one byte by byte through a decoder that keeps its state
- **B** `haproxy-163`: every chunk goes through the decoder that keeps its state
- **C** `bun-044`: the cut character at the end (three bytes at most) is kept and copied in front of the next chunk; then the fast decoder
- **D** `bun-044`: the kept bytes are finished with the first bytes of the next chunk, the rest goes to the fast decoder where it lies
- **E**: all chunks are joined and decoded once at the end. Not if something must come out before the stream has ended.

## Go straight to

- shape: ASCII, perhaps a rare other character; size: chunks of about 64 bytes: **E**. Gain over A 1.29-2.3x, B 1.75-6.1x, C 1.62-3.1x, D 1.33-2.4x.
  - If something must come out before the stream has ended: **A** (`haproxy-163`). Gain over B 1.36-2.7x, C 1.17-1.72x, D 0.96-1.13x.
- shape: ASCII, perhaps a rare other character; size: chunks of 1 KB or more: **A** (`haproxy-163`). Gain over B 1.31-9.7x, C 0.94-1.44x, D 0.88-1.05x, E 0.93-1.26x. Slower than D in "ASCII with some emoji, chunks of about 65536, 93 % end between characters, ns per KB" (compiled with AVX-512).
- shape: a script with two or three bytes for each character; size: chunks of about 64 bytes: **E**. Gain over A 1.55-3.3x, B 1.59-4.1x, C 1.59-1.82x, D 1.34-1.68x.
  - If something must come out before the stream has ended: **D** (`bun-044`). Gain over A 1.16-1.97x, B 1.19-2.4x, C 0.97-1.18x.
- shape: a script with two or three bytes for each character; size: chunks of 1 KB or more: **D** (`bun-044`). Gain over A 1.51-3.6x, B 1.58-5.0x, C 1.01-1.09x, E 0.95-1.06x.
- Anything else: **D** (`bun-044`), the best over all measured cases without special needs. Gain over A 0.88-3.6x. Slower than A in "ASCII, chunks of about 64, 100 % end between characters, ns per KB" (compiled for plain x86-64).

## Notes

- The stream was known to be valid. If it is not, test it, also the bytes kept between two chunks and those left at the very end.
- A chunk can be shorter than the missing rest of a character: C and D must keep collecting.
