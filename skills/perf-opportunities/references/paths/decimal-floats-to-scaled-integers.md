# Decimal floats to scaled integers

Problem: Multiply each float of a block by a power of ten, round it, test whether it comes back bit for bit, and store it as a whole number or in a list of exceptions.

Search words: nan, alp, lossless

## Versions

- **A**: rounded with floor and tests of the rest
- **B**: rounded by the function of the library (half to even)
- **C** `highway-049`: rounded by adding and subtracting a large constant with the sign of the value
- **D** `highway-049` + `opus-095`: the same, in short loops over eight values that do one step each; the exceptions are looked for behind them

## Go straight to

- size: any: **D** (`highway-049` + `opus-095`). Gain over A 1.86-6.5x, B 1.09-5.2x, C 1.31-6.4x.

## Notes

- See the path `scale-of-decimal-floats` to choose the powers of ten.
- See the path `decimal-floats-in-few-bits` if it is open in which form the column is stored.
- The constant works for sizes below 2^52. Larger values, infinity and NaN fail the test for the way back and go to the exceptions.
- Options that let the compiler reorder floating point sums remove the constant.
- Test for -0 as well if A or B is kept.
- Not exactly the same result: within the sign of zero: A and B store -0 as 0; C and D put it into the list of exceptions.
