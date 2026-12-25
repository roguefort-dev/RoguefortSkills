# Any number that is not zero

Problem: Is any number of a list not zero?

Search words: nonzero, all zero

## Versions

- **A**: a compare and a branch for each number, with an exit at the first hit
- **B**: each number is compared, all answers are joined with OR, no exit
- **C** `eigen-061`: the numbers themselves are joined with OR and compared once at the end
- **D** `memchr-021`: the answers of 32 numbers are joined before each exit
- **E** `eigen-061` + `memchr-021`: 32 numbers themselves are joined with OR before each exit
- **F** `eigen-061` + `memchr-021`: 256 numbers themselves are joined before each exit

## Go straight to

- size: about 16 numbers: **C** (`eigen-061`). Gain over A 1.28-2.2x, B 1.00-1.02x, D 1.00-2.3x, E 1.00-2.3x, F 0.99-2.4x.
- size: about 100 numbers or more: **D** (`memchr-021`). Gain over A 1.28-11x, B 1.00-101x, C 0.93-100x, E 0.99-1.00x, F 0.97-8.3x.
- Anything else: **D** (`memchr-021`), the best over all measured cases without special needs. Gain over A 0.94-11x.

## Notes

- See the path `any-item-passes-a-test` for any other test.
- Real numbers: the bits of -0 are not all zero, so joining the raw values finds it, a compare with 0 does not.
