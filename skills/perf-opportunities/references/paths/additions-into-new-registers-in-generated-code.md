# Additions into new registers in generated code

Problem: Machine code that a program writes adds two registers, or a register and a constant, into a third one.

Search words: lea, three-operand, code generation

## Versions

- **A**: mov copies one operand, then add
- **B** `ppsspp-037` + `ppsspp-056`: one lea does both

## Go straight to

- size: any: **A**. Gain over B 1.00-1.01x.

## Notes

- The processor of this measurement drops the copy by itself, so the shorter form is not faster. It saves bytes of code, and it leaves the flags alone.
