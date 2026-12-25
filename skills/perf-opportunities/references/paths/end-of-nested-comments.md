# End of nested comments

Problem: Find the end of a comment that can hold other comments.

Search words: lexer, nested comment, depth, memchr

## Versions

- **A**: two characters are compared at every place
- **B**: the next opening and the next closing marker are both searched again at each marker
- **C** `oxc-049`: the places of the next opening and of the next closing marker are remembered; only the one that was used is searched again
- **D**: one search for whichever marker comes first
- **E**: bit masks for blocks of 64 bytes, one step for each marker
- **F** `memchr-021`: blocks of 64 bytes without any marker are skipped after one test, others are read one by one

## Go straight to

- shape: a marker about every 40 bytes: **E**. Gain over A 5.1-5.9x, B 2.5-3.0x, C 1.74-2.4x, D 1.27-1.80x, F 5.1-6.0x.
- shape: a marker about every 1,000 bytes:
  - Compiled for plain x86-64: **D**. Gain over A 16-19x, B 1.93-2.5x, C 1.39-1.41x, E 1.17-1.24x, F 1.91-2.2x.
  - Compiled with AVX-512 allowed: **E**. Gain over A 23-34x, B 2.3-3.2x, C 1.73-1.77x, D 1.32-1.39x, F 2.6-3.3x.
- shape: a marker every 20,000 bytes or more: **F** (`memchr-021`). Gain over A 22-42x, B 2.3-2.8x, C 1.50-1.83x, D 1.04-1.47x, E 1.02-1.31x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 5.1-41x.

## Notes

- Decide what an unclosed comment means. Here the end of the text counts as its end.
