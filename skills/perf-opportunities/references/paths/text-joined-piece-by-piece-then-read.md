# Text joined piece by piece then read

Problem: A text grows piece by piece and is then read in one part.

Search words: string builder, concatenation, rope, quadratic

## Versions

- **A**: each step makes a new text with all characters so far
- **B** `re2-037`: one buffer that doubles when full; the piece is appended in place. Not if an older state of the text must stay readable.
- **C** `capnp-013`: texts below 13 characters copied, longer ones joined by a tree node; flattened when read
- **D** `capnp-013`: a tree node for every piece; flattened when read
- **E** `luajit-112`: a list of the pieces; when read, all lengths are added, one buffer allocated, each piece copied
- **F** `brotli-072`: blocks of growing size that are never moved, joined when read. Not if an older state of the text must stay readable.
- **G**: blocks of 64 bytes, joined when read. Not if an older state of the text must stay readable.

## Go straight to

- size: about 3 pieces: **A**. Gain over B 0.97-1.19x, C 2.1-2.5x, D 2.1-2.4x, E 1.00-1.12x, F 1.12-1.27x, G 1.12-1.25x.
- size: 30 pieces or more; order: each piece goes to the end; use: read once at the end:
  - Compiled for plain x86-64: **E** (`luajit-112`). Gain over A 3.1-42x, B 0.86-1.02x, C 1.52-2.8x, D 1.44-2.3x, F 0.95-1.25x, G 1.19-2.2x. Slower than B in "100,000 pieces, read once at the end" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B** (`re2-037`). Gain over A 2.8-39x, C 1.50-3.0x, D 1.41-2.9x, E 0.94-1.40x, F 0.93-1.38x, G 1.21-2.3x.
    - If an older state of the text must stay readable: **E** (`luajit-112`). Gain over A 3.0-37x, C 1.59-2.7x, D 1.50-2.0x.
- size: 30 pieces or more; order: each piece goes to the front; use: read once at the end: **E** (`luajit-112`). Gain over A 2.9-39x, B 2.2-27x, C 1.87-2.8x, D 1.72-2.1x, F 1.07-1.22x, G 1.33-2.1x.
- size: thousands of pieces; use: the whole text is read again and again while it grows: **B** (`re2-037`). Gain over A 36-38x, C 24-26x, D 25-27x, E 22-25x, F 6.5-6.6x, G 4.0-4.2x.
  - If an older state of the text must stay readable: **E** (`luajit-112`). Gain over A 1.54-1.60x, C 1.06x, D 1.08-1.12x.
- Anything else: **E** (`luajit-112`), the best over all measured cases without special needs. Gain over A 0.90-42x. Slower than A in "3 pieces, read once at the end" (compiled for plain x86-64).

## Notes

- See the path `nested-text-assembly` if functions return texts that others put into larger ones.
- See the path `log-line-from-its-parts` if the text is one short line with a known number of parts.
- C, D and E point to the pieces: these must stay unchanged until the text is read.
