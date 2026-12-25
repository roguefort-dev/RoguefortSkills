# Call from translated code

Problem: Carry out an instruction in translated code that needs a helper function, while registers of the program are kept in registers of the processor.

Search words: register allocation, calling convention, spill

## Versions

- **A**: all kept registers are written back before the call and loaded again when they are needed
- **B**: the same, and registers that a call may change are given out first
- **C** `ppsspp-040`: only the registers that a call may change are written back; the others stay
- **D** `dolphin-262`: the helper is made to keep all registers but its own few, so nothing is written back. Not if the helper is a common compiled function that may change any register it is allowed to.
- **E** `melonds-094`: the work of the helper is written into the block, and there is no call

## Go straight to

- hits: 1 instruction in 12 needs the helper: **E** (`melonds-094`). Gain over A 3.1-3.2x, B 3.0-3.2x, C 2.9-3.1x, D 1.12x.

## Notes

- See the path `translated-loop-in-machine-code` for the way the rest of the program is translated.
- See the path `values-in-registers-during-calls` if the helper cannot be written into the block, and several calls follow each other.
- See the path `more-values-than-kept-registers` if calls are rare, and there are too few registers for all values.
- The helper was short. For a long one the difference between the versions matters less, and E makes the code much larger.
