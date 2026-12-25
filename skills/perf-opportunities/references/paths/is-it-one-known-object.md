# Is it one known object

Problem: Compare many references with one well-known object, such as the value true.

Search words: pointer comparison

## Versions

- **A**: the address is read again from a table of roots for each comparison
- **B** `v8-152`: the address is a constant in the code, the references are compared one at a time. Not if the address of the object is known only when the program runs.
- **C** `v8-152`: the address is a constant, in a plain loop that the compiler can turn into vector code. Not if the address of the object is known only when the program runs.

## Go straight to

- size: any: **C** (`v8-152`). Gain over A 2.0-5.8x, B 2.1-5.0x.
  - If the address of the object is known only when the program runs: **A**.

## Notes

- See the path `is-this-object-permanent` if the question is about a whole group of objects.
- Loads that are volatile or atomic keep the compiler from making vector code.
- If the address is found when the program runs but cannot change during the loop, read it once before the loop. The compiler can then make vector code of the loop as in C. This form was not measured.
