# More values than kept registers

Problem: Generated code works on more values than there are registers that a call leaves alone; calls are rare.

Search words: register allocation, spill, callee-saved, shrink wrap

## Versions

- **A**: only registers that survive a call are used; the other values stay in memory, and each operation on them loads and stores
- **B** `melonds-093`: the registers that a call may overwrite hold values too; they are written to memory before each call and loaded after it

## Go straight to

- rate: about one call for every 100 operations: **B** (`melonds-093`). Gain over A 2.2x.

## Notes

- See the path `values-in-registers-during-calls` if several calls follow each other.
- See the path `call-from-translated-code` if calls are frequent, about one instruction in 12.
- B gets worse the more calls there are: with a call after every few operations measure again.
