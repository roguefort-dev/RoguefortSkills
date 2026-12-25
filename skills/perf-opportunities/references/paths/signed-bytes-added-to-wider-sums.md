# Signed bytes added to wider sums

Problem: Add rows of signed bytes to one row of 16-bit sums.

Search words: nnue, widen, accumulator, sign extension

## Versions

- **A**: each byte is doubled into both halves of a 16-bit lane and shifted down by 8, then added, 16 lanes at a time
- **B**: a plain loop that the compiler turns into wide registers
- **C** `dolphin-097`: each byte is joined with the mask of a comparison with zero, which is its upper half
- **D**: an instruction widens 16 bytes to 16-bit lanes. Needs AVX2.
- **E** `ffmpeg-176`: the bytes of two rows are interleaved, and one instruction multiplies by one and adds the pairs
- **F** `ffmpeg-176`: the same with 32 bytes. Needs AVX2.
- **G** `faiss-050`: all rows of a group are added as 16-bit words with two bytes in each and once more shifted down by 8; the two bytes are separated once at the end
- **H** `faiss-050`: the same with 32 bytes. Needs AVX2.

## Go straight to

- size: rows are added one at a time: **D**. Gain over A 1.54-1.98x, B 0.93-2.1x, C 1.34-1.97x, G 1.85-4.6x, H 1.30-2.2x.
  - On a processor without AVX2: **A**. Gain over B 0.97-1.10x, C 0.87-0.99x, G 1.24-2.3x. Slower than C in "1 rows of 1024, 64 MB" (compiled for plain x86-64).
- size: 2 rows are added together: **F** (`ffmpeg-176`). Gain over A 1.91-3.0x, B 1.09-3.2x, C 1.71-2.9x, D 1.25-1.59x, E 1.24-1.94x, G 1.86-4.2x, H 1.33-1.98x.
  - On a processor without AVX2: **E** (`ffmpeg-176`). Gain over A 1.46-1.52x, B 1.54-1.63x, C 1.37-1.51x, G 1.51-2.2x.
- size: 8 rows or more are added together; use: the rows are in the cache: **F** (`ffmpeg-176`). Gain over A 2.5-3.1x, B 1.34-3.4x, C 2.3-3.0x, D 1.40-1.65x, E 1.40-1.96x, G 1.51-4.1x, H 0.88-1.98x. Slower than H in "100 rows of 256, in cache" (compiled with AVX-512).
  - On a processor without AVX2: **E** (`ffmpeg-176`). Gain over A 1.55-1.56x, B 1.66-1.73x, C 1.51-1.54x, G 0.95-1.92x.
- size: 8 rows or more are added together; use: the rows come from memory: **H** (`faiss-050`). Gain over A 2.8-2.9x, B 1.48-2.8x, C 2.4-2.6x, D 1.83-1.88x, E 1.76-1.85x, F 1.41-1.48x, G 1.15-1.39x.
  - On a processor without AVX2: **G** (`faiss-050`). Gain over A 2.0-2.4x, B 2.0-2.3x, C 1.84-2.2x, E 1.33-1.53x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.90-2.0x. Slower than A in "8 rows of 1024, in cache" (compiled for plain x86-64).

## Notes

- All versions work modulo 65,536 and give the same sums, also when these wrap. For sums that must not wrap, at most 256 rows may be added to a sum that starts at 0.
- G and H turn the sign of each byte and take off 128 for each row at the end.
- E needs SSSE3.
- The versions with registers work on whole registers. The rest of a row needs the simple loop.
