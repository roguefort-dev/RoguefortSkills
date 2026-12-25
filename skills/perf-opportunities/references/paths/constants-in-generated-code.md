# Constants in generated code

Problem: Generated code adds, masks and combines a register with constants.

Search words: immediate, encoding, peephole, constant materialization

## Versions

- **A**: each constant is moved into a register first
- **B** `flycast-061`: the constant stands inside the instruction

## Go straight to

- size: any: **B** (`flycast-061`). Gain over A 1.22x.

## Notes

- An instruction holds at most 32 bits of a constant, with its sign extended for 64-bit registers.
