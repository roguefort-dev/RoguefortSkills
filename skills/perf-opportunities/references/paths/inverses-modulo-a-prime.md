# Inverses modulo a prime

Problem: Inverses of numbers modulo a large prime.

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

- size: one number: **E** (`boringssl-062`). Gain over A 4.2-4.5x, B 4.3-4.5x, C 1.91-2.1x, D 2.9-3.2x, F 4.2-4.5x, G 1.92-2.1x, H 1.03x.
  - If the input is secret: **C** (`boringssl-010`). Gain over A 2.1-2.2x, B 2.1-2.2x, F 2.2x, G 1.01-1.02x.
- size: two numbers or more: **H** (`boringssl-009` + `boringssl-062`). Gain over A 7.9-143x, B 8.1-141x, C 3.6-68x, D 5.5-101x, E 1.86-30x, F 1.12-4.3x, G 1.07-2.0x.
  - If the input is secret: **G** (`boringssl-009` + `boringssl-010`). Gain over A 4.2-133x, B 4.1-131x, C 1.93-63x, F 1.04-2.2x.
- Anything else: **G** (`boringssl-009` + `boringssl-010`), the best over all measured cases without special needs.

## Notes

- One zero in the batch makes every result zero: replace zeros by one and put the zeros back at the end; for secret inputs do this without a branch.
- Zero has no inverse: A, B, C and E give zero, but D never ends. Test for it first.
