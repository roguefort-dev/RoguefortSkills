# Top of a stack read often

Problem: Keep a small state for each open level of a tree; the state of the innermost level is read once or many times in each step.

Search words: sentinel, null object, cached top, always valid, depth

## Versions

- **A**: each read asks whether the stack is empty and takes a default value then
- **B** `sqlite-103`: the default value lies at the bottom of the stack, so a read needs no test
- **C**: the current state is kept in a variable beside the stack; a new level pushes the old state

## Go straight to

- use: the state is read once in each step: **A**. Gain over B 0.93-1.02x, C 0.92-1.05x.
- use: the state is read 8 times in each step: **C**. Gain over A 1.31-1.44x, B 1.24-1.45x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.95-1.44x.

## Notes

- See the path `stack-of-rare-values` if the value of a level is large and mostly missing.
- The test in A nearly always has the same answer. Leaving it out, as in B, changed the time by a few percent only.
- In B a level that closes too much would take the default away. Test it when a level is closed.
