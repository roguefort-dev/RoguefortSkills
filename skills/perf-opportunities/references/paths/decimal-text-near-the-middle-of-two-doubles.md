# Decimal text near the middle of two doubles

Problem: Turn a decimal text with many digits into the nearest double when it lies almost exactly between two of them.

Search words: strtod, float parsing, big integer, halfway

## Versions

- **A**: the digits are kept as a decimal number that is shifted until the double can be read off (as in the standard library)
- **B** `simdjson-088`: the two nearest doubles are found from the first 19 digits; if they differ, the text and the middle between them are compared as large integers

## Go straight to

- size: any: **B** (`simdjson-088`). Gain over A 1.54-1.79x.

## Notes

- This is the rare slow way. Texts with up to 19 digits should not come here at all.
- B was written for normal numbers. Very small numbers (denormals) and overflow need cases of their own.
- B takes the first 19 digits, so the text must not begin with zeros.
