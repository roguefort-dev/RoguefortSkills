# Solve triangular system for many right sides

Problem: Solve one lower triangular system of equations for 64 right sides, which are stored by rows (all values of one unknown side by side).

Search words: trsm, forward substitution, cholesky

## Versions

- **A**: one right side after another; each step reads a column of the right sides
- **B**: one right side after another; it is copied to a row first, solved there with a sum in lanes, and copied back
- **C** `ppsspp-240`: 8 right sides at once, each lane another one; each row ends with a division
- **D** `ppsspp-240` + `pcsx2-101`: the same; the pivot is inverted once for each group of 8, if its inverse is a normal number, and the row is multiplied by it
- **E** `ppsspp-240` + `pcsx2-101` + `eigen-010`: blocks of 16 unknowns are solved as in D; the effect on all later rows is subtracted as a product of matrices whose sums stay in registers
- **F** `ppsspp-240` + `pcsx2-101` + `eigen-010`: the same with blocks of 64 unknowns

## Go straight to

- size: up to 16 unknowns: **D** (`ppsspp-240` + `pcsx2-101`). Gain over A 5.1-10x, B 7.7-13x, C 1.20-1.41x.
- size: 64 unknowns or more: **E** (`ppsspp-240` + `pcsx2-101` + `eigen-010`). Gain over A 6.0-17x, B 1.58-5.1x, C 0.99-2.7x, D 0.99-2.7x, F 0.99-1.11x.
- Anything else: **D** (`ppsspp-240` + `pcsx2-101`), the best over all measured cases without special needs. Gain over A 5.1-10x.

## Notes

- See the path `solve-triangular-system` if there is one right side.
- C to F are written for a number of right sides that can be divided by 8. The rest needs a loop of its own.
- No version looks for a zero on the diagonal.
- Not exactly the same result: within rounding: D to F multiply by the inverse of the pivot, and the products are added in another order.
