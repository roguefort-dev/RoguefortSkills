# Integer to float in generated code

Problem: Generated code converts integers to floats, which writes only the lowest lane of the target register.

Search words: false dependency, xor zeroing, cvtsi2ss

## Versions

- **A**: the conversion writes into a register that something else used before
- **B** `dolphin-258`: xorps clears the register right before the conversion

## Go straight to

- order: the register was last used as a full vector by a slow operation: **B** (`dolphin-258`). Gain over A 3.7-3.8x.
- order: nothing that is still running wrote to the register: **A**. Gain over B 0.98-0.99x.
- Anything else: **B** (`dolphin-258`), the best over all measured cases without special needs. Gain over A 1.01-3.8x.

## Notes

- The upper lanes are zero then. If they are needed, they must be put back.
