# Norms of shrinking columns

Problem: Keep the length (norm) of every remaining column of a matrix up to date, while each step removes the first item of all columns.

Search words: qr, pivoting, householder, downdate

## Versions

- **A**: the norms are computed anew from all remaining items after each step
- **B**: the removed item is taken out of the norm by a formula, without any test. Goes wrong for some inputs.
- **C** `kfr-004`: the square of the removed item is taken off a sum of squares, which is computed anew every 16 steps. Goes wrong for some inputs.
- **D** `eigen-031`: the removed item is taken out by a formula, and a norm is computed anew when too many digits are lost

## Go straight to

- size: about 8 rows: **A**. Gain over B 1.92-2.4x, C 1.27-1.63x, D 2.5-3.2x.
- size: 80 to 100 rows: **C** (`kfr-004`). Gain over A 1.68-3.5x, B 1.00-1.37x, D 1.60-1.92x.
  - If the input is not known to be harmless: **D** (`eigen-031`). Gain over A 0.88-2.1x. Slower than A in "large first items, 8 columns of 80" (compiled with AVX-512).
- size: 400 rows or more: **B**. Gain over A 7.4-20x, C 1.08-1.96x, D 1.22-1.78x.
  - If the input is not known to be harmless: **D** (`eigen-031`). Gain over A 5.4-16x.
- Anything else: **D** (`eigen-031`), the best over all measured cases without special needs. Gain over A 0.31-16x. Slower than A in "large first items, 8 columns of 8" (compiled for plain x86-64).

## Notes

- B and C can lose all digits when the removed items are much larger than the rest.
- After an item that is infinite or not a number has left a column, A is right again at once and C after its next fresh sum. B and D stay wrong.
- Not exactly the same result: within 1 part in a million for A and D; B and C can lose all digits.
