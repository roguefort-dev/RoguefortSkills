# Choice by data in translated code

Problem: Carry out an instruction in translated code that takes one of two values, depending on data.

Search words: conditional move, cmov, select

## Versions

- **A**: a comparison and a branch around a move
- **B** `duckstation-213`: a comparison and a conditional move

## Go straight to

- hits: the choice changes at random: **B** (`duckstation-213`). Gain over A 1.32-1.38x.
- hits: the choice is always the same: **A**. Gain over B 1.21-1.22x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `comparison-result-in-translated-code` if the result is just 0 or 1.
- See the path `translated-loop-in-machine-code` for the way the rest of the program is translated.
- The conditional move always waits for both values. The branch is free as long as the processor guesses it.
