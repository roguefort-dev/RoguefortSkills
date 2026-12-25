# Conditions combined again and again

Problem: Combine conditions over yes/no inputs with "and", "or" and "not", and ask whether two are equal or can both be true.

Search words: bdd, truth table, satisfiability, canonical, hash consing

## Versions

- **A**: a decision tree of its own for each condition; equality walks both trees
- **B** `polars-046`: the same trees with a 128-bit hash in each node; equal hashes are taken as equal trees. Not if someone may choose the conditions in order to make two hashes equal.
- **C** `postgresql-111`: equal nodes stored once in a table and compared by number; "not" makes new nodes
- **D** `uv-044`: equal nodes stored once, "not" is one bit of the number; results are not kept
- **E** `uv-044`: the same, and the results of "and" are kept in a second table
- **F** `dolphin-173`: one bit for each possible input; "and", "or" and "not" go word by word. Not if there are more than about 14 inputs.

## Go straight to

- hits: most conditions are "always": **D** (`uv-044`). Gain over A 4.8x, B 5.1x, C 1.94-1.95x, E 1.05-1.07x, F 11x.
- size: about 8 inputs; hits: nearly every step combines conditions: **F** (`dolphin-173`). Gain over A 15-16x, B 15x, C 5.3-5.5x, D 2.3x, E 3.6-3.7x.
  - If there are more than about 14 inputs: **D** (`uv-044`). Gain over A 6.7-6.9x, B 6.4-6.6x, C 2.3-2.4x, E 1.54-1.60x.
- size: about 14 inputs: **D** (`uv-044`). Gain over A 5.3x, B 5.4x, C 1.99-2.0x, E 1.39-1.43x, F 1.63-1.84x.
- Anything else: **D** (`uv-044`), the best over all measured cases without special needs. Gain over A 4.8-6.9x.

## Notes

- The room of F doubles with each input: 2 to the power of the inputs, in bits, for each condition.
- The tables of C, D and E only grow: throw them away together when the work is done.
- Without kept results, "and" of two large conditions can visit the same pair of nodes very often: keep them (E) if conditions get large.
- Not exactly the same result: within an accident that does not happen by chance: B takes two trees with the same 128-bit hash as equal.
