# Value of a hex literal

Problem: Turn the digits of a hexadecimal literal such as `0xFF_FF`, which are known to be valid, into a number.

Search words: lexer, swar

## Versions

- **A**: the literal is copied without its separators; a float is multiplied by 16 and each digit is added
- **B**: the same without the copy: separators are skipped in the loop
- **C**: the copy goes to the integer parser of the library
- **D** `oxc-060`: an integer is shifted by 4 bits for each digit; separators are skipped in the same loop
- **E** `oxc-060` + `curl-090`: the digit comes from a table of 256 bytes that marks separators: the loop runs once as if there were none, and once more, skipping them, if a mark was seen
- **F** `oxc-060` + `simdjson-089`: the last eight bytes are read as one word and turned into 32 bits with three shifts and masks; if the word has a separator, the shift loop does the work. Not if the 16 bytes in front of the end of the literal may not be read.

## Go straight to

- shape: no separators, or in 1 literal of 10: **F** (`oxc-060` + `simdjson-089`). Gain over A 12-20x, B 3.8-8.7x, C 9.2-15x, D 1.75-3.0x, E 1.53-2.3x.
  - If the 16 bytes in front of the end of the literal may not be read: **E** (`oxc-060` + `curl-090`). Gain over A 7.3-9.5x, B 2.2-4.3x, C 5.6-7.0x, D 1.04-1.34x.
- shape: separators in every literal: **D** (`oxc-060`). Gain over A 5.7-6.6x, B 1.97-3.0x, C 4.5-5.9x, E 0.99-1.20x, F 1.04-1.30x.
- Anything else: **E** (`oxc-060` + `curl-090`), the best over all measured cases without special needs. Gain over A 5.4-9.5x.

## Notes

- See the path `long-number-from-hex-text` if the text is a long number of many words.
- See the path `hexadecimal-text-to-bytes` if the digits stand for bytes.
- More than 16 digits do not fit into 64 bits: the shifts lose the upper ones without a sign. A float holds every value exactly only up to 13 digits.
