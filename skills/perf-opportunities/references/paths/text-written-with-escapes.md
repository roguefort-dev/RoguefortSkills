# Text written with escapes

Problem: Write a text as JSON into an output buffer: quotes, backslashes and control characters get a backslash form, all other bytes are copied.

Search words: swar, serialize

## Versions

- **A**: each byte is tested and appended on its own
- **B**: room for six times the length is made once; each byte goes through a table and is stored without another test for room. Takes more memory.
- **C** `jpegturbo-032` + `haproxy-086`: 8 bytes are tested as one word and stored at once if none is special; else byte by byte. Takes more memory.
- **D** `envoy-077`: the first special byte is searched, all before it is copied as a block, the rest goes byte by byte
- **E** `postgresql-125`: four bytes are tested one by one, then the next special byte is searched 16 bytes at a time and the run is copied
- **F** `postgresql-125`: the next special byte is searched 16 bytes at a time, and the run before it is copied as a block
- **G** `simdjson-095`: 16 bytes are stored at once and tested; after a special byte the next block starts right behind it. Takes more memory.
- **H** `yyjson-010` + `postgresql-125`: a mark beside the text says that nothing in it is special, and it is copied as one block; else as F. Not if nothing is known about the text from an earlier pass.

## Go straight to

- size: about 8 bytes: **B**. Gain over A 1.39-1.87x, C 1.02-1.43x, D 1.23-1.65x, E 1.39-1.82x, F 1.46-1.75x, G 0.85-1.28x, H 0.91-1.73x. Slower than G in "about 8 bytes, one in 40 bytes" (compiled with AVX-512).
  - If memory is tight: **H** (`yyjson-010` + `postgresql-125`). Gain over A 0.81-1.81x, D 0.72-1.54x, E 0.98-1.54x, F 1.01-1.61x. Slower than A in "about 8 bytes, one in 4 bytes" (compiled for plain x86-64), D in "about 8 bytes, one in 4 bytes" (compiled with AVX-512).
    - If nothing is known about the text from an earlier pass: **D** (`envoy-077`). Gain over A 1.01-1.19x, E 0.98-1.45x, F 0.97-1.40x.
- size: about 40 bytes; hits: none, or special bytes in 5% of the texts: **H** (`yyjson-010` + `postgresql-125`). Gain over A 10-12x, B 4.8-6.7x, C 3.5-4.0x, D 1.82-2.0x, E 2.4-2.6x, F 1.77-2.0x, G 2.7-3.2x.
  - If nothing is known about the text from an earlier pass: **F** (`postgresql-125`). Gain over A 5.5-6.3x, B 2.6-3.4x, C 1.86-2.0x, D 0.95-1.03x, E 1.28-1.36x, G 1.41-1.64x.
- size: about 40 bytes; hits: 1 special byte in 40, or more of them: **G** (`simdjson-095`). Gain over A 1.93-2.3x, B 1.22-1.39x, C 1.32-1.78x, D 1.11-1.45x, E 1.25-2.3x, F 1.18-2.5x, H 1.12-2.4x.
  - If memory is tight: **D** (`envoy-077`). Gain over A 1.33-2.1x, E 1.09-1.68x, F 1.03-1.71x, H 0.98-1.69x.
- size: 500 bytes and more; hits: none, or special bytes in 5% of the texts: **H** (`yyjson-010` + `postgresql-125`). Gain over A 29-64x, B 8.8-24x, C 3.8-6.4x, D 2.2-3.5x, E 2.2-3.4x, F 1.94-3.4x, G 1.50-2.7x.
  - If nothing is known about the text from an earlier pass: **G** (`simdjson-095`). Gain over A 13-30x, B 5.6-8.9x, C 1.89-3.0x, D 1.12-1.70x, E 1.16-1.57x, F 1.13-1.47x.
    - If memory is tight: **F** (`postgresql-125`). Gain over A 11-21x, D 0.99-1.16x, E 1.00-1.11x.
- size: 500 bytes and more; hits: 1 special byte in 40, or more of them: **G** (`simdjson-095`). Gain over A 2.9-5.2x, B 1.51-2.4x, C 1.51-2.9x, D 1.36-2.2x, E 1.30-3.7x, F 1.16-3.4x, H 1.15-3.4x.
  - If memory is tight: **D** (`envoy-077`). Gain over A 1.50-2.7x, E 0.96-1.79x, F 0.85-1.76x, H 0.84-1.74x. Slower than F in "about 100000 bytes, one in 40 bytes" (compiled for plain x86-64), H in "about 100000 bytes, one in 40 bytes" (compiled for plain x86-64).
- Anything else: **D** (`envoy-077`), the best over all measured cases without special needs. Gain over A 1.01-21x.

## Notes

- See the path `text-handed-on-with-escapes` if a text without special bytes can be handed on as it is.
- See the path `quote-a-name` if only the quote is special, and it is doubled.
- See the path `end-of-header-value` if the end of a text and bad bytes in it are searched, and nothing is written.
- See the path `signs-of-markup-written-as-names` if the text goes into a page of HTML.
- See the path `copy-text-with-rare-escapes` if the escapes are read back.
- The mark was given for free. A reader of the text has to set it, and every change of the text has to clear it.
