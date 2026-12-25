# Inner program that gets parameters

Problem: Run a small program again and again on blocks of samples, when a caller gives it inputs and takes its result.

Search words: vm, shader, vectorized, interpreter

## Versions

- **A**: all inputs are copied into variables of the inner program before each run, the result is copied back
- **B** `csound-044`: at set-up the operations of the inner program are pointed at the variables of the caller; nothing is copied. Not if the inner program writes to an input.
- **C** `csound-044`: the same, but an input that the inner program writes to is still copied
- **D** `kafka-071`: an input is copied only if its version number has moved since the last run; the result is copied back. Not if the inner program writes to an input.

## Go straight to

- size: 2 to 6 operations in the inner program: **B** (`csound-044`). Gain over A 1.51-3.5x, C 1.03-1.41x, D 1.20-2.3x.
  - If the inner program writes to an input: **C** (`csound-044`). Gain over A 1.38-2.7x.
- size: about 20 operations in the inner program: **C** (`csound-044`). Gain over A 1.12-1.27x, B 0.93-1.02x, D 1.05-1.17x.
- Anything else: **C** (`csound-044`), the best over all measured cases without special needs. Gain over A 1.12-2.7x.

## Notes

- B and C need variables that stay at the same address, and an output that is not also an input of the inner program.
- D is right only if each write to an input raises its version number.
