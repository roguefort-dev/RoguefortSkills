# Slot of a size known late

Problem: The remainder of a signed whole number and a positive size that is known only at run time; the result has the sign of the number.

Search words: modulo, floor, multiply-high

## Versions

- **A**: the remainder operator of the language
- **B** `v8-107`: a test whether the size is a power of two: then a mask on the absolute value, else the remainder
- **C** `netty-095`: a mask without a test, with the sign taken off before and put back afterwards. Not if the size can be no power of two.
- **D** `mimalloc-028`: a 64-bit multiplier is stored beside the size, and two multiplications give the remainder. Not if a size is used only a few times, or numbers do not fit into 32 bits.

## Go straight to

- rate: the size is one power of two for all numbers: **B** (`v8-107`). Gain over A 1.60-3.2x, C 0.96-1.20x, D 1.30-2.1x.
- rate: the size is one other number for all: **A**. Gain over B 0.96-1.86x, D 1.00-1.55x.
- rate: the size changes from number to number: **A**. Gain over B 1.55-3.9x, D 1.30-2.2x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `slot-in-a-table-whose-size-is-a-prime` if the remainder chooses the bucket of a hash table.
- See the path `code-parameter-from-a-known-sum` if the quotient is wanted and only the place of its highest bit counts.
- See the path `code-parameter-for-residuals` if that quotient is the mean of the values of a block.
- See the path `time-cut-to-a-unit` if the divisor is one of a few units of time, for a whole column.
- Measured on a processor with a fast division. Where a division takes dozens of cycles, B and D gain more; that was not measured.
- In 32 bits the smallest number has no absolute value: take it as an unsigned number.
- For the size 1 the multiplier of D is 2^64 and must be allowed to wrap to 0; the remainder is then right.
- For the size 0 the operator stops the program, but B and C give a number back without a word: test the size where it is set.
