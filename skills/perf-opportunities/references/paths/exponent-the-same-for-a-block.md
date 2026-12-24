# Exponent the same for a block

Problem: Turn whole numbers that share one decimal exponent into floats.

## Versions

- **A**: the sign of the exponent is tested and the power looked up for each number
- **B**: the same loop, in a form in which the compiler can see that the exponent never changes
- **C** `mesen2-010`: the exponent is tested once, with a loop of its own for zero, negative and positive

## Go straight to

- size: any: **C** (`mesen2-010`). Gain over A 1.88-5.9x, B 0.96-1.13x.

## Notes

- See the path `raise-a-block-to-a-common-exponent` if the numbers stay whole.
- The compiler moves the test out by itself only if it can prove that nothing in the loop changes the exponent; a call or a pointer in the loop prevents that.
