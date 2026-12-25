# Short forms for 32 bit values in generated code

Problem: Generated code masks, shifts and adds values of 32 bits.

Search words: lea, ubfx, barrel shifter, instruction fusion

## Versions

- **A**: instructions on 64-bit registers, with a sign extension at the load
- **B** `pcsx2-185`: instructions on 32-bit registers, and a load of 16 bits with zeros above instead of a mask

## Go straight to

- size: any: **B** (`pcsx2-185`). Gain over A 1.42-1.46x.

## Notes

- A 32-bit instruction clears the upper half of its register. If a sign is needed there, keep the long form.
- Part of the gain comes from the load that already masks, and part from a move that is no longer needed at the end.
