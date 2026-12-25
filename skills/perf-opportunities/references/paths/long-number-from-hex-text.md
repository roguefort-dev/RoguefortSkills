# Long number from hex text

Problem: Read a long number from hexadecimal text.

Search words: big integer, bignum, parsing, nibble, radix

## Versions

- **A**: the whole number is multiplied by 16 for each digit
- **B** `yyjson-040`: 15 digits are gathered in a word, then the whole number is multiplied once
- **C** `oxc-060`: each digit is put into its place with shifts, starting at the last digit
- **D** `oxc-060` + `curl-090`: shifts, and the value of a digit comes from a table with 256 entries
- **E** `oxc-060` + `simdjson-089`: shifts, and 8 letters are checked and joined in one word

## Go straight to

- size: up to 16 digits: **D** (`oxc-060` + `curl-090`). Gain over A 4.9-5.1x, B 4.0-4.1x, C 4.2-4.3x, E 1.04-1.07x.
- size: 64 digits or more: **E** (`oxc-060` + `simdjson-089`). Gain over A 16-42x, B 10-19x, C 12-15x, D 1.59-1.74x.
- Anything else: **E** (`oxc-060` + `simdjson-089`), the best over all measured cases without special needs. Gain over A 4.6-42x.

## Notes

- See the path `wide-decimal-text-to-a-number` if the text is decimal and has at most 38 digits.
- See the path `long-number-in-decimal-text` if the number is written in decimal.
- The shifts work only for bases that are powers of two, and the 8 letters at once only for base 16.
- Not for secret keys: the table is read at a place that depends on the digit, and a wrong letter ends some versions early.
