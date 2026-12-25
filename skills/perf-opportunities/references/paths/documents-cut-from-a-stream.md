# Documents cut from a stream

Problem: Cut a stream of JSON objects into single documents that are parsed later.

Search words: bracket matching, quote, ndjson, prefix xor

## Versions

- **A**: a parser that checks and converts every value
- **B** `arrow-032`: only quotes, escapes and nesting are followed, byte by byte with comparisons
- **C** `arrow-032`: the same with a table of the kinds of bytes
- **D** `arrow-032` + `simdjson-046` + `simdjson-010`: bit masks for 64 bytes at a time; texts are masked out, and only the brackets outside are visited
- **E** `simdjson-017`: only the line breaks are searched. Not if the documents do not each end with a line break, or hold raw line breaks.

## Go straight to

- size: any: **E** (`simdjson-017`). Gain over A 2.5-14x, B 2.0-13x, C 2.1-11x, D 2.5-6.4x.
  - If the documents do not each end with a line break, or hold raw line breaks:
    - Compiled for plain x86-64: **C** (`arrow-032`). Gain over A 1.17-1.35x, B 0.95-1.17x, D 1.12-1.30x.
    - Compiled with AVX-512 allowed: **D** (`arrow-032` + `simdjson-046` + `simdjson-010`). Gain over A 1.96-2.3x, B 1.59-1.97x, C 1.65-1.71x.

## Notes

- Only A checks the documents while it cuts; a broken document can shift the cuts of the ones behind it.
