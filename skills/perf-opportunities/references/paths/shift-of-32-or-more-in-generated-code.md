# Shift of 32 or more in generated code

Problem: Generated code for another processor shifts a 32-bit value left by 0 to 63, and shifts of 32 or more must give zero.

Search words: emulation, conditional move, guest

## Versions

- **A**: a test of the count with a branch for 32 and more
- **B** `dolphin-114`: the value lies in a 64-bit register and is shifted there; the low half is the result

## Go straight to

- rate: counts below and above 32 in no order: **B** (`dolphin-114`). Gain over A 6.6-6.7x.
- rate: counts always below 32: **A**. Gain over B 0.94-0.96x.
- Anything else: **B** (`dolphin-114`), the best over all measured cases without special needs. Gain over A 1.04-6.7x.

## Notes

- For shifts to the right the upper half of the register must be zero, or hold copies of the sign for a signed shift.
