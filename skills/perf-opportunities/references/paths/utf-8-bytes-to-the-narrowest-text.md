# Utf 8 bytes to the narrowest text

Problem: Decode valid UTF-8 into a text with 1, 2 or 4 bytes for every letter, as few as its largest letter allows.

Search words: unicode, latin-1, ascii

## Versions

- **A**: decoded into 4 bytes for each letter; the largest letter is searched with a comparison for each; then the text is copied to its width
- **B** `scylladb-057`: the same, but the letters are joined with OR, and only the result is tested
- **C**: decoded into 4 bytes for each letter and left so. Takes more memory.
- **D** `ppsspp-104` + `duckdb-115`: a first pass over the bytes, 16 at a time, finds the number of letters and the largest first byte; then one loop for the right width
- **E** `redis-076`: letters are written with 1 byte each until one does not fit; then the text so far is copied to 2 bytes, later to 4
- **F** `redis-076` + `sqlite-111`: the same, and 8 bytes of ASCII at a time are taken without decoding
- **G** `redis-076` + `sqlite-111`: the first byte outside ASCII decides: if it cannot belong to a letter below 256, the text gets 2 bytes for each letter from the start; otherwise the rest is searched for a higher one

## Go straight to

- shape: ASCII only: **G** (`redis-076` + `sqlite-111`). Gain over A 3.5-26x, B 2.9-20x, C 1.90-13x, D 0.85-2.5x, E 1.82-14x, F 1.09-1.82x. Slower than D in "ASCII, 100000 letters" (compiled with AVX-512).
- shape: Cyrillic or Chinese: **E** (`redis-076`). Gain over A 1.12-1.43x, B 1.01-1.28x, C 0.88-1.13x, D 1.08-1.43x, F 0.97-1.26x, G 1.00-1.17x. Slower than C in "Cyrillic, 100000 letters" (compiled for plain x86-64).
- shape: ASCII with one emoji near the end; size: 30 letters: **C**. Gain over A 1.55-1.58x, B 1.33-1.36x, D 1.02-1.21x, E 1.46-1.56x, F 1.29x, G 1.07-1.16x.
  - If memory is tight: **D** (`ppsspp-104` + `duckdb-115`). Gain over A 1.30-1.52x, B 1.13-1.30x, E 1.21-1.53x, F 1.07-1.27x, G 0.96-1.05x.
- shape: ASCII with one emoji near the end; size: 1,000 letters or more: **F** (`redis-076` + `sqlite-111`). Gain over A 5.2-7.5x, B 4.0-6.5x, C 2.8-4.5x, D 1.30-2.1x, E 3.3-4.7x, G 1.51-2.0x.
- shape: ASCII with a few accents of western Europe: **F** (`redis-076` + `sqlite-111`). Gain over A 2.0-3.4x, B 1.70-2.8x, C 1.24-1.99x, D 0.94-1.46x, E 1.22-2.2x, G 0.96-1.20x.
- Anything else: **G** (`redis-076` + `sqlite-111`), the best over all measured cases without special needs. Gain over A 1.03-26x.

## Notes

- See the path `numbers-stored-in-the-smallest-width` if numbers and not letters are stored.
- See the path `validate-mostly-plain-text` to test the input first.
- See the path `is-the-text-plain-ascii` if the only question is whether all bytes are plain ASCII.
- See the path `utf-8-to-utf-16-on-windows` if the result must be UTF-16.
- The input must be valid UTF-8 already: a wrong or cut letter at the end is read past the buffer or gives a wrong letter.
- C has another result type: always 4 bytes for a letter, where the others need 1 for ASCII and 2 for Cyrillic and Chinese.
- G searches the rest only if the first byte outside ASCII is 0xC2 or 0xC3. Without this look it took about the same time.
