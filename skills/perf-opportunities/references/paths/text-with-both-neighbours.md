# Text with both neighbours

Problem: Go over a text in a loop that needs the byte before and the byte behind each place, with 0 outside of the text.

Search words: sentinel, bounds check, boundary, peeled

## Versions

- **A**: each round tests for both ends of the text
- **B** `lz4-051`: a text of up to 1,022 bytes is copied as a whole between two zeros; longer ones as E
- **C** `fmt-045`: the first and last 16 bytes are done on padded copies, the middle in place
- **D** `duckstation-066`: zeros are written next to the text for the run, and the old bytes are put back. Not if the bytes next to the text cannot be written, or another thread may read them.
- **E**: the first and the last byte are done by hand, the loop runs over the rest without a test

## Go straight to

- use: a state goes from byte to byte: **E**. Gain over A 1.04-1.24x, B 1.00-1.40x, C 0.94-1.38x, D 0.97-1.10x.
- use: a count that the compiler can put into lanes; size: 2 to 100 bytes:
  - Compiled for plain x86-64: **E**. Gain over A 1.07-3.0x, B 1.27x, C 1.19-1.20x, D 1.03-1.09x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.32-1.94x, C 1.24-1.86x, D 1.08-1.64x, E 1.07-1.56x.
- use: a count that the compiler can put into lanes; size: 500 bytes and more: **E**. Gain over A 3.0-14x, B 1.00-1.38x, C 0.98-1.21x, D 0.97-1.08x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.64-14x. Slower than A in "count in lanes, 2 to 32 bytes: ns per text" (compiled with AVX-512).

## Notes

- See the path `short-filter-over-blocks-of-a-stream` if the data come in blocks and the neighbours lie in the block before.
- For a state that goes from byte to byte the versions differ little from 33 bytes on.
- Texts of 0 and 1 byte need a way of their own in E.
