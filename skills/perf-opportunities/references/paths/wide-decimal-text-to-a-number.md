# Wide decimal text to a number

Problem: Turn a text of up to 38 decimal digits into a number of 128 bits.

Search words: uint128, swar, atoi

## Versions

- **A**: for each digit all four 32-bit words of the number times ten, plus the digit
- **B**: a 128-bit number times ten plus the digit, for each digit
- **C** `yyjson-040`: 9 digits are gathered in a 32-bit word; then all four words times 10^9, plus the group
- **D** `yyjson-040`: 19 digits are gathered in a 64-bit word; then one step in 128 bits
- **E** `yyjson-040` + `simdjson-089`: the same with groups of 16 digits; 8 of them at a time are tested and converted in one 64-bit word

## Go straight to

- size: 1 to 9 digits: **D** (`yyjson-040`). Gain over A 1.15-1.17x, B 0.97-1.04x, C 1.16-1.21x, E 1.08-1.11x.
- size: 10 to 38 digits: **E** (`yyjson-040` + `simdjson-089`). Gain over A 1.73-2.6x, B 1.19-1.99x, C 1.24-1.67x, D 1.02-1.35x.
- Anything else: **D** (`yyjson-040`), the best over all measured cases without special needs. Gain over A 1.15-1.96x.

## Notes

- See the path `decimal-text-with-an-overflow-test` if the number has 32 or 64 bits.
- See the path `decimal-text-to-a-long-number` if the number may have any length.
- See the path `long-number-from-hex-text` if the text is hexadecimal.
- No version tests for an overflow: 38 digits always fit.
- 1 in 20 texts had a wrong character; all versions refuse it.
