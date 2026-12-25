# End of a comment

Problem: Find the end of a block comment and tell whether there is a line break in it.

Search words: set bits, bitmask, trailing zeros, lexer

## Versions

- **A**: a vector search for the next star or line break, which stops at each of them
- **B**: one byte at a time
- **C** `oxc-045`: after the first line break only stars are searched
- **D** `oxc-045`: after the first line break a star and the slash behind it are compared at once
- **E** `memchr-011`: the masks for ends and for line breaks are joined into one test
- **F**: both masks are made for each block, and line breaks do not stop the loop

## Go straight to

- size: 15 bytes: **F**. Gain over A 0.92-1.51x, B 2.1-2.9x, C 0.84-1.37x, D 0.83-1.27x, E 1.01-1.07x. Slower than C in "15 bytes, a break only near the end" (compiled for plain x86-64), D in "15 bytes, a break only near the end" (compiled for plain x86-64).
- size: 60 bytes or more; shape: at most one line break: **A**. Gain over B 3.4-20x, C 0.93-1.24x, D 0.98-1.24x, E 1.17-2.5x, F 1.10-2.1x.
- size: 60 bytes; shape: many lines without other stars: **F**. Gain over A 2.4-2.5x, B 4.2-4.6x, C 1.53-1.68x, D 1.57-1.72x, E 1.96-2.0x.
- size: 60 bytes; shape: many lines that begin with a star: **F**. Gain over A 2.8-2.9x, B 3.9-4.3x, C 2.6-2.7x, D 1.56-1.71x, E 2.0-2.1x.
- size: 400 bytes or more; shape: many lines without other stars: **C** (`oxc-045`). Gain over A 4.1-13x, B 10-31x, D 1.04-1.46x, E 3.7-11x, F 1.00-2.1x.
- size: 400 bytes or more; shape: many lines that begin with a star: **D** (`oxc-045`). Gain over A 5.1-13x, B 8.2-19x, C 4.0-9.2x, E 3.7-7.8x, F 0.85-1.92x. Slower than F in "400 bytes, lines of 40 with stars" (compiled with AVX-512).
- Anything else: **D** (`oxc-045`), the best over all measured cases without special needs. Gain over A 0.80-13x. Slower than A in "20000 bytes, one line" (compiled with AVX-512).

## Notes

- The vector loops read some bytes behind the end of the text, so the buffer needs room there.
- The loops need a comment that is closed.
