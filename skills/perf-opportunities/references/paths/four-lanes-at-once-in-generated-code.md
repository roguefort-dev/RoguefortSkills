# Four lanes at once in generated code

Problem: Generated code does the same arithmetic on the four numbers of a vector.

Search words: constant folding, slp

## Versions

- **A**: each number is loaded and multiplied on its own, then all are joined into a register
- **B** `ppsspp-222`: the four numbers are loaded, multiplied and added as one vector

## Go straight to

- size: any: **B** (`ppsspp-222`). Gain over A 2.9x.
