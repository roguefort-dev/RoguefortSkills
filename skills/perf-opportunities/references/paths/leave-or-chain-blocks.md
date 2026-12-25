# Leave or chain blocks

Problem: Run a program that is cut into prepared blocks, where the next block is known only at the end of each one.

Search words: interpreter, block linking, jump cache

## Versions

- **A**: each block returns to an outer loop, which looks up the next block and calls it
- **B** `ppsspp-283`: the function that runs a block looks up the next one itself and goes on
- **C**: the exit of a block keeps the place of the next one after the first lookup

## Go straight to

- size: any:
  - Compiled for plain x86-64: **B** (`ppsspp-283`). Gain over A 1.05-1.23x, C 1.00-1.44x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 0.97-1.01x, C 0.94-1.56x.

## Notes

- See the path `returns-from-called-code` if machine code is generated and the question is how a call comes back.
- B and C must still stop when the time for this turn is over. The links of C must be cut when a block is thrown away or made again.
