# Many small handlers

Problem: Run many small operations whose operand is known in advance.

Search words: superinstruction, specialization, immediate, opcode

## Versions

- **A**: a special function for each operand, called through a table
- **B** `mgba-045`: one general function that gets the operand as an argument

## Go straight to

- size: any: **B** (`mgba-045`). Gain over A 1.03-1.48x.

## Notes

- See the path `requests-through-many-stages` if the same few requests run through much code.
- The operation has about 60 instructions. Special functions can pay if the operand removes a good part of the work, or if only one or two different operands occur.
