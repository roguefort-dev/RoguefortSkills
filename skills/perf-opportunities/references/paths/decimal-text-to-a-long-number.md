# Decimal text to a long number

Problem: Turn a long decimal text into a binary number of any length.

Search words: bignum, big integer, radix conversion, divide and conquer

## Versions

- **A**: for each digit the number so far is multiplied by ten
- **B** `luajit-075`: 9 digits are read into a small number, then the long number is multiplied once by 10^9
- **C**: the same with 19 digits, as many as fit into 64 bits
- **D** `rayon-027`: parts of 19 digits are joined in pairs, level by level, with plain long multiplication
- **E** `rayon-027`: the same tree of pairs, large products by the method of Karatsuba
- **F** `rayon-027`: the same, and the powers of ten for each level are kept for the next number
- **G** `rayon-027`: blocks of about 300 digits from left to right, 19 at a time; only the blocks are joined in pairs, powers kept

## Go straight to

- size: up to about 10,000 digits: **C**. Gain over A 1.69-19x, B 0.99-2.2x, D 3.4-6.9x, E 2.6-6.9x, F 1.85-4.8x, G 1.01-1.95x.
- size: about 100,000 digits or more: **G** (`rayon-027`). Gain over B 3.0x, C 1.28-1.55x, D 4.0-4.1x, E 1.40-1.42x, F 1.09-1.11x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 1.69-19x.

## Notes

- See the path `wide-decimal-text-to-a-number` if 38 digits are the most.
- See the path `long-number-in-decimal-text` if the number is written, not read.
- Test before that the text has only digits.
- The kept powers together are about as long as the longest number.
