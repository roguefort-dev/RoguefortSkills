# Four small colours in generated code

Problem: Generated code spreads four colours of 4 bits each over the four bytes of a register.

Search words: pdep, nibble, expand, unpack

## Versions

- **A**: a shift and a mask for each colour, joined by OR
- **B** `dolphin-202`: one pdep with the mask of the places. Needs BMI2.

## Go straight to

- size: any: **B** (`dolphin-202`). Gain over A 2.2x.
  - On a processor without BMI2: **A**.

## Notes

- Processors of AMD before Zen 3 have a pdep that takes many steps, up to hundreds. Ask for the processor and not only for BMI2.
