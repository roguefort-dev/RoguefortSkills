# Bit test and branch in generated code

Problem: Machine code that a program writes tests one bit of a register and branches by it.

## Versions

- **A**: bt copies the bit into the carry flag, then jc or jnc
- **B** `duckstation-024`: test with a constant that has this bit, then jz or jnz

## Go straight to

- rate: the branch goes the same way each time: **B** (`duckstation-024`). Gain over A 1.16-1.52x.
- rate: the branch goes either way at random: **A**. Gain over B 0.96-0.97x.
- Anything else: **B** (`duckstation-024`), the best over all measured cases without special needs. Gain over A 1.03-1.52x.

## Notes

- For bits from 32 on, test has no constant that is long enough; bt or a shift is needed there.
