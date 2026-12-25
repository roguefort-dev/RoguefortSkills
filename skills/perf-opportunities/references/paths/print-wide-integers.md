# Print wide integers

Problem: Write whole numbers of 128 or 256 bits in decimal.

Search words: bignum, itoa, radix

## Versions

- **A**: one wide division by ten for each digit
- **B** `abseil-059` + `duckdb-104`: the number is an array of 32-bit words, divided by 10^9 each time; words that became zero are left out, and nine digits are written two at a time
- **C** `duckdb-104`: only for 128 bits: 18 digits at a time with the wide division of the compiler
- **D** `abseil-059` + `duckdb-104`: 18 digits at a time; the quotient comes from multiplications with a fixed reciprocal and a correction

## Go straight to

- size: 128 or 256 bits; hits: small and large values: **D** (`abseil-059` + `duckdb-104`). Gain over A 3.4-11x, B 1.06-1.80x, C 1.18-1.51x.

## Notes

- See the path `long-number-in-decimal-text` if the numbers have thousands of digits.
- See the path `digits-of-a-16-digit-number` if the numbers fit into 64 bits.
- The version with nine digits is the simplest one for any number of words.
