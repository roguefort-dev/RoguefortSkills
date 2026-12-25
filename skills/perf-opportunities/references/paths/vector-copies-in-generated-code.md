# Vector copies in generated code

Problem: Generated code computes with vectors while the inputs of each step stay in use.

Search words: avx, three-operand, register allocation, destructive

## Versions

- **A**: a copy with movaps before each instruction that overwrites its first operand
- **B** `dolphin-251`: the forms with three operands, which leave both inputs as they are. Not if a processor without AVX must run it.

## Go straight to

- size: any: **B** (`dolphin-251`). Gain over A 1.42-1.43x.
  - If a processor without AVX must run it: **A**.

## Notes

- Do not mix both kinds of forms in one piece of code while the upper halves of the long registers are in use.
