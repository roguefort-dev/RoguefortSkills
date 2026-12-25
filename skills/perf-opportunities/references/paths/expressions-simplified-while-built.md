# Expressions simplified while built

Problem: Fold constants, join equal expressions and apply simple rules in a list of expressions in which operands come before their users.

Search words: peephole, constant folding, value numbering, one pass

## Versions

- **A**: three passes over all expressions (constants, equal ones, rules), again until a round changes nothing
- **B** `wasmtime-009`: each expression is simplified when it is added, then looked up in a table of the existing ones; only a new one is stored
- **C** `ffmpeg-022`: after the first walk only the users of changed expressions are looked at again
- **D** `flycast-004`: each of the three passes runs once. Not exact.
- **E**: the three passes as in A, but after each change the scan starts again at the first expression

## Go straight to

- size: any: **B** (`wasmtime-009`). Gain over A 2.5-4.6x, C 1.34-2.0x, D 1.15-1.65x, E 8.2-16x.

## Notes

- See the path `repeated-operations-in-straight-code` if variables are written again, so that equal text can mean another value.
- B needs finished operands. In a loop, an operand that comes later has to be looked at again.
- The rules here are for whole numbers. With real numbers x + 0 and x * 0 have other results for -0, NaN and infinity.
- A, C and D go on after a change, see `ispc-003`. E was measured with the shortest lists only: its time for each expression grows with the length of the list.
- Not exactly the same result: within the numbers of the expressions that are left; D can also leave some that another pass would remove.
