# Long number below a fixed limit

Problem: Test whether a number of 32 bytes, lowest byte first, is below a fixed limit just above a power of two.

Search words: constant time, canonical

## Versions

- **A**: every byte is compared under masks, from the top to the bottom
- **B**: four words are subtracted from the limit; the last borrow is the answer
- **C**: byte by byte from the top, stops at the first difference. Its time depends on the input: not for secrets.
- **D** `netty-088`: word by word from the top, stops at the first difference. Its time depends on the input: not for secrets.
- **E** `sqlite-099`: the upper 4 bits first: if they are zero, the number is below the limit; else all bytes under masks. Its time depends on the input: not for secrets.
- **F** `sqlite-099`: the upper 4 bits first: if they are zero, the number is below the limit; else the words are subtracted. Its time depends on the input: not for secrets.
- **G** `fmt-003`: the top word first; only if it equals the limit, all bytes under masks. Its time depends on the input: not for secrets.

## Go straight to

- hits: nearly all numbers are far below the limit: **F** (`sqlite-099`). Gain over A 39-45x, B 1.51-1.64x, C 1.03-1.15x, D 1.01-1.02x, E 1.02-1.11x, G 1.02-1.03x.
  - If the input is secret: **B**. Gain over A 23-30x.
- hits: any bytes, or about half too large: **D** (`netty-088`). Gain over A 38-44x, B 1.48-1.63x, C 1.07-1.27x, E 25-42x, F 1.86-5.8x, G 1.93-6.6x.
  - If the input is secret: **B**. Gain over A 23-30x.
- hits: numbers made to share their upper half with the limit:
  - Compiled for plain x86-64: **B**. Gain over A 30x, C 3.5-4.3x, D 0.99-1.00x, E 30-33x, F 1.58-2.5x, G 31-33x.
  - Compiled with AVX-512 allowed: **D** (`netty-088`). Gain over A 26-28x, B 1.12-1.19x, C 3.4-4.6x, E 28-29x, F 1.36-3.2x, G 28-29x.
    - If the input is secret: **B**. Gain over A 23x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 23-30x.

## Notes

- Public numbers, such as a part of a signature, may use the versions whose time shows the number.
