# Bit reversal in generated code

Problem: Machine code that a program writes reverses the order of the 32 bits of a register.

Search words: bit reversal, rbit, bswap

## Versions

- **A**: a loop of 32 steps that moves one bit each
- **B** `ppsspp-037`: bswap, then groups of 4, 2 and 1 bits change places by shifts and masks

## Go straight to

- size: any: **B** (`ppsspp-037`). Gain over A 9.7-9.8x.
