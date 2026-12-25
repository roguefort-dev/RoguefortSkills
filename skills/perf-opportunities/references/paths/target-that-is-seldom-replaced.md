# Target that is seldom replaced

Problem: Many places in a program use the same routine, whose code is now and then replaced by another one.

Search words: code patching, trampoline, inline cache, indirect call

## Versions

- **A**: each place points to a record, and the record points to the present code
- **B** `duckstation-336`: each place points to the code itself; a list of the places of each target is kept, and all are changed when the code is replaced. Not if it is not known which places use a target.
- **C** `duckstation-142`: each place holds a number, and one dense array holds the present code for each number
- **D** `sqlite-087`: each place keeps the code and a version number; if any target was replaced, it asks the record again

## Go straight to

- size: about 100 targets with some 1,000 places; rate: a target is replaced after 50 uses, 2,000 uses or never: **A**. Gain over B 0.90-1.13x, C 1.17-1.40x, D 1.11-3.9x. Slower than B in "100 targets, 970 users, never replaced" (compiled with AVX-512).
- size: about 50,000 targets with some 400,000 places; rate: a target is replaced after 50 uses, 2,000 uses or never: **B** (`duckstation-336`). Gain over A 1.50-2.4x, C 1.43-2.3x, D 1.55-5.2x.
  - If it is not known which places use a target: **A**. Gain over C 0.95-1.01x, D 0.68-2.4x. Slower than D in "50000 targets, 421502 users, never replaced" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `global-names-of-a-running-program` if names are looked up in tables.
- With about 100 targets B was a little faster than A if targets are seldom replaced, and a little slower if they are replaced after 50 uses.
- With 50,000 targets the times of B differ much between runs, but it was the first in every one.
- A use reads a number from the code here. With a real call other costs come on top.
- If other threads run the code, a place must be changed with one atomic write.
