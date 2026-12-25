# Decimal text with an overflow test

Problem: Turn a decimal text into a number of 32 or 64 bits, and refuse texts that are wrong or too large.

Search words: atoi, integer parsing, overflow check, swar

## Versions

- **A**: for each digit the largest number that still fits is worked out as (largest value - digit) / 10
- **B**: for each digit a comparison with a tenth of the limit, which the compiler knows
- **C** `yyjson-019`: zeros in front are skipped; all digits but the last possible one are taken without a test, and only this one is tested
- **D** `simdjson-091`: zeros in front are skipped; the number may wrap; afterwards the count of digits and the size decide

## Go straight to

- size: numbers of up to 9 digits: **A**. Gain over B 0.91-1.00x, C 0.81-1.09x, D 1.04-1.21x. Slower than C in "3 to 3 digits to u64" (compiled for plain x86-64).
- size: numbers that nearly fill the type (8 to 10 digits for 32 bits, 15 to 20 for 64): **C** (`yyjson-019`). Gain over A 1.25-1.50x, B 1.26-1.41x, D 1.03-1.16x.
- Anything else: **C** (`yyjson-019`), the best over all measured cases without special needs. Gain over A 0.92-1.50x.

## Notes

- See the path `wide-decimal-text-to-a-number` if the number has 128 bits.
- See the path `number-field-of-a-request` if the field is known to be short enough for the type, and only other characters must be refused.
- With short numbers all versions lie within 1.3 times of each other.
- D: 20 digits need the first digit and the wrapped value together; with 32 bits the sum is kept in 64.
