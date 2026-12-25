# Lexer for a small language

Problem: Cut the source text of a small language into tokens.

Search words: tokenizer, scanner

## Versions

- **A**: a character is decoded, then asked for each class in turn; names are read byte by byte
- **B** `sqlite-100`: a table gives the class of the first byte, and a switch goes to its code
- **C** `sqlite-100`: a table of functions by first byte; the position is a field in memory
- **D** `simdutf-044`: a table of functions; the position is passed in and returned in registers
- **E** `sqlite-100` + `highway-029`: as B; names are read 16 bytes for each test of the end
- **F** `sqlite-100` + `oxc-074`: as B; names are read with a vector compare that folds upper and lower case
- **G** `sqlite-100` + `simdjson-021`: as B; names are read without a test for the end, because a zero byte behind the text stops them
- **H** `simdutf-044` + `highway-029`: as D; names are read 16 bytes for each test of the end
- **I** `simdutf-044` + `oxc-074`: as D; names are read with the vector compare
- **J** `sqlite-100` + `yyjson-048`: as B; kind, start and end of a token packed in one 128-bit number
- **K** `simdutf-044` + `yyjson-048`: as D with packed tokens

## Go straight to

- shape: names of usual length, or many comments: **F** (`sqlite-100` + `oxc-074`). Gain over A 1.00-1.43x, B 1.10-1.27x, C 1.08-1.44x, D 1.03-1.36x, E 1.03-1.30x, G 0.97-1.29x, H 1.07-1.35x, I 0.96-1.08x, J 1.07-1.63x, K 1.03-1.46x.
- shape: names of one or two letters, or mostly numbers: **B** (`sqlite-100`). Gain over A 1.09-1.28x, C 1.09-1.40x, D 1.06-1.16x, E 1.00-1.14x, F 0.98-1.07x, G 0.93-1.13x, H 1.05-1.14x, I 0.99-1.16x, J 0.99-1.13x, K 1.05-1.27x.
- shape: mostly long strings: **A**. Gain over B 0.94-1.18x, C 1.06-1.30x, D 1.04-1.26x, E 0.97-1.15x, F 0.84-1.11x, G 0.95-1.20x, H 1.00-1.20x, I 0.86-1.13x, J 0.99-1.28x, K 1.05-1.29x. Slower than F in "long strings, 100000 bytes" (compiled for plain x86-64), I in "long strings, 100000 bytes" (compiled for plain x86-64).
- Anything else: **B** (`sqlite-100`), the best over all measured cases without special needs. Gain over A 0.85-1.28x. Slower than A in "long strings, 1000 bytes" (compiled for plain x86-64).

## Notes

- All versions read a few bytes past the end; the text needs 32 zero bytes behind it.
- Every byte from 128 on counts as a part of a name; A also needs valid UTF-8.
