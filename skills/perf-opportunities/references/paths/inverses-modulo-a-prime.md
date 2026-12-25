# Inverses modulo a prime

Problem: Inverses of numbers modulo a large prime.

Search words: batch inversion, modular exponentiation, gcd, montgomery

## Versions

- **A**: the power p - 2, bit by bit, for each number
- **B** `boringssl-002`: the same, but starting from the number and not from one
- **C** `boringssl-010`: the power with a planned chain of squares and products
- **D**: halving of long numbers. Its time depends on the input: not for secrets.
- **E** `boringssl-062`: many steps on the low word, applied to the long numbers at once. Its time depends on the input: not for secrets.
- **F** `boringssl-009`: one inverse for the whole batch, bit by bit
- **G** `boringssl-009` + `boringssl-010`: one inverse for the batch, planned chain
- **H** `boringssl-009` + `boringssl-062`: one inverse for the batch, steps on the low word. Its time depends on the input: not for secrets.

## Go straight to

- size: one number: **E** (`boringssl-062`). Gain over A 4.2-4.6x, B 4.3-4.5x, C 1.91-2.1x, D 3.0-3.2x, F 4.3-4.6x, G 1.93-2.1x, H 1.04x.
  - If the input is secret: **C** (`boringssl-010`). Gain over A 2.2x, B 2.1-2.3x, F 2.2x, G 1.01x.
- size: two numbers or more: **H** (`boringssl-009` + `boringssl-062`). Gain over A 7.9-140x, B 8.0-139x, C 3.5-64x, D 5.5-98x, E 1.86-31x, F 1.12-4.4x, G 1.03-2.0x.
  - If the input is secret: **G** (`boringssl-009` + `boringssl-010`). Gain over A 4.2-134x, B 4.1-132x, C 1.93-61x, F 1.07-2.2x.
- Anything else: **G** (`boringssl-009` + `boringssl-010`), the best over all measured cases without special needs. Gain over A 2.1-134x.

## Notes

- One zero in the batch makes every result zero: replace zeros by one and put the zeros back at the end; for secret inputs do this without a branch.
- Zero has no inverse: A, B, C and E give zero, but D never ends. Test for it first.
