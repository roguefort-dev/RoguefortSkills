# Add with limits in generated code

Problem: Generated code adds four signed 32-bit numbers and stops at the largest and the smallest one instead of going round.

Search words: saturating add, clamp

## Versions

- **A**: the signs are shifted down and compared, and the limit is made from the sign of the first number
- **B** `pcsx2-069`: two exclusive ors give the overflow in the top bit, one shift makes a mask of it

## Go straight to

- size: any: **B** (`pcsx2-069`). Gain over A 1.11-1.12x.
