# Number field of a request

Problem: Turn a whole text field into a number, and refuse it if it holds anything but digits.

Search words: atoi, swar, integer parsing, validation

## Versions

- **A**: one digit at a time, with a test for each one
- **B**: the parser of the standard library, which also tests for an overflow
- **C** `curl-091` + `redis-055`: the length is tested first; then one table load for each digit, and all tests for a wrong character are joined and asked once at the end
- **D**: four digits at a time as one 32-bit word, tested and converted with a few multiplications
- **E** `simdjson-089`: eight digits at a time as one 64-bit word
- **F**: the last 16 bytes of the field in a vector: a mask removes what is not part of the field, then one test and a few multiply-and-add steps. Not if the 16 bytes that end with the field may not all be read. Not on a processor without SSE4.1.

## Go straight to

- size: the length changes from field to field: **F**. Gain over A 1.50-3.4x, B 3.0-6.4x, C 1.71-3.8x, D 1.64-3.9x, E 1.86-3.6x.
  - If the 16 bytes that end with the field may not all be read: **A**. Gain over B 1.78-2.0x, C 1.09-1.26x, D 1.08-1.24x, E 1.05-1.24x.
- size: always 4 digits: **D**. Gain over A 1.04-1.22x, B 2.6-3.1x, C 1.15-1.60x, E 1.24-1.38x, F 1.00-1.34x.
- size: always 8 digits or more: **F**. Gain over A 1.38-3.3x, B 2.7-7.4x, C 1.21-2.4x, D 1.09-2.7x, E 1.17-2.1x.
  - If the 16 bytes that end with the field may not all be read: **E** (`simdjson-089`). Gain over A 1.16-1.81x, B 2.2-4.0x, C 0.93-1.27x, D 0.94-1.44x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `decimal-text-with-an-overflow-test` if a number that is too large for its type must be refused.
- Fields of more than 19 digits are not treated in the same way: B refuses numbers that do not fit, C refuses all of them, and the others give a wrong number. Test the length first.
- Many library parsers also accept a plus sign, and some accept spaces. Test for them before B.
