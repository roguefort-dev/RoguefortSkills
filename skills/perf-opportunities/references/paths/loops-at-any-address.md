# Loops at any address

Problem: Place the code of a small hot loop in memory.

Search words: alignment, uop cache, fetch

## Versions

- **A**: the loop begins wherever the code before it ends
- **B** `zstd-144`: the loop begins at a multiple of 32 bytes
- **C** `luajit-059`: only a small hot loop is moved, and only so far that it lies inside one block of 32 bytes

## Go straight to

- size: a loop of about 25 bytes: **C** (`luajit-059`). Gain over A 1.12-1.13x, B 1.00x.

## Notes

- The gain is for loops that run often and fit one or two blocks. Padding in front of other loops makes the code larger and is run through each time.
- A is the mean over all starting addresses; a single build can be much better or worse.
