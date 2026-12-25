# Registers needed by straight code

Problem: Find how many values are needed at the same time at most in a list of instructions without branches.

Search words: register pressure, liveness, max live

## Versions

- **A**: for each position, the rest of the list is searched for values that were made before it
- **B** `luajit-084`: one walk from the last instruction to the first: a value enters a hash set at its last use and leaves it where it is made
- **C** `luajit-084`: the same walk with an ordered set
- **D** `luajit-084` + `curl-015`: the same walk with a bit for each value and a counter
- **E** `luajit-084` + `curl-015`: the same walk with a byte for each value and a counter
- **F**: one walk notes the last use of each value, a second one counts what begins and ends

## Go straight to

- size: any: **E** (`luajit-084` + `curl-015`). Gain over A 74-82x, B 5.4-8.7x, C 14-33x, D 1.07-1.43x, F 1.15-1.55x.

## Notes

- The values must have small numbers in the order of the instructions. If they do not, number them first.
- Clear only as many bits or bytes as there are values, and keep the array for the next piece of code.
- Values that are needed after the last instruction must be in the set, and in the count, before the walk begins. A result that nobody uses is not counted, though it needs a register for a moment.
