# Long division by a secret number

Problem: Divide a long number by another long number that must stay secret.

Search words: constant time, remainder, modular reduction, barrett

## Versions

- **A**: one step for each bit of the number; the subtraction always runs, and a mask chooses the result
- **B** `boringssl-003`: the first bits, which cannot lead to a subtraction, are loaded at once; then bit by bit under masks. Not if no lower limit for the length of the divisor is public.

## Go straight to

- shape: the divisor is at most half as long as the number: **B** (`boringssl-003`). Gain over A 1.12-2.0x.
  - If no lower limit for the length of the divisor is public: **A**.
- shape: both have the same length: **B** (`boringssl-003`). Gain over A 221-252x.
  - If no lower limit for the length of the divisor is public: **A**.
- shape: only half of the stored length of the divisor is promised: **B** (`boringssl-003`). Gain over A 1.33-1.34x.
  - If no lower limit for the length of the divisor is public: **A**.
- shape: no limit is known: **A**. Gain over B 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `product-brought-below-a-long-modulus` if the divisor is a fixed prime just below a power of two.
- See the path `constant-for-a-long-modulus` if only the constant for scaled products modulo a number is wanted.
- Treat a divisor of zero apart, and make that test public only if it may be.
- Long division by words is many times faster in most cases, but its time depends on the numbers: only for numbers that are public.
