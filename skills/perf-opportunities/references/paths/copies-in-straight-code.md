# Copies in straight code

Problem: Remove needless copies from a piece of code without branches that was translated one for one from a stack machine.

Search words: copy propagation, coalescing, ssa, bytecode

## Versions

- **A**: every copy is carried out
- **B** `ppsspp-128`: one pass replaces reads of a copy by its source, with a list of all known copies; a second pass drops results that nobody reads. Not if somebody can look at the slots in the middle of the piece (a debugger, an exception).
- **C** `ppsspp-128`: the same with a version number for each slot in place of the list. Not if somebody can look at the slots in the middle of the piece (a debugger, an exception).
- **D** `ppsspp-128`: the same, and known constants are written into the instructions. Not if somebody can look at the slots in the middle of the piece (a debugger, an exception).
- **E** `ppsspp-128`: the same, and a result goes straight to the variable to which it was copied next. Not if somebody can look at the slots in the middle of the piece (a debugger, an exception).

## Go straight to

- rate: the piece runs once: **A**. Gain over B 2.9-3.4x, C 1.98-2.3x, D 2.0-2.3x, E 1.87-2.4x.
- rate: the piece runs 20 times or more: **E** (`ppsspp-128`). Gain over A 1.49-14x, B 1.45-4.9x, C 1.30-5.1x, D 1.09-1.25x.
  - If somebody can look at the slots in the middle of the piece (a debugger, an exception): **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The time of the pass is part of the measurement.
- D and E swap the two operands if the first is a constant: only for operations in which the order does not matter.
- Not exactly the same result: within the temporary slots: the variables have the same values at the end.
