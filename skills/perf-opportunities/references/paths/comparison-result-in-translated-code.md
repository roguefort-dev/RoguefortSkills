# Comparison result in translated code

Problem: Put the result of a comparison into a register as 0 or 1 in translated x86-64 code.

Search words: setcc, flags, xor, movzx

## Versions

- **A**: two registers get the constants 0 and 1, and a conditional move takes one of them
- **B** `flycast-062`: the comparison, then an instruction that sets one byte, then the byte is widened in the same register
- **C** `flycast-062`: the register is cleared before the comparison; then only its lowest byte is set

## Go straight to

- size: any: **A**. Gain over B 1.44-1.46x, C 0.94x.

## Notes

- See the path `choice-by-data-in-translated-code` if two other values are to be chosen from.
- See the path `translated-loop-in-machine-code` for the way the rest of the program is translated.
- Clear the register before the comparison, because the usual way to clear it changes the flags. That needs a register that is not one of the two operands.
- Measured with half of the instructions comparisons whose results are all read.
