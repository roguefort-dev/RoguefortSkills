# Packet numbers seen before

Problem: Refuse packets whose number was seen before or is older than a window.

## Versions

- **A**: a hash set of all numbers
- **B** `boringssl-128`: the highest number and one bit for each of the last ones; all bits are shifted when it rises
- **C** `boringssl-090`: a ring of bits indexed by the number; its words are cleared when the window moves on
- **D** `boringssl-090`: a ring that holds the number itself in each place, so nothing is cleared. Takes more memory.

## Go straight to

- size: a window of up to 256 numbers; use: speed counts: **D** (`boringssl-090`). Gain over A 4.3-35x, B 1.11-4.3x, C 1.12-1.86x.
  - If memory is tight: **C** (`boringssl-090`). Gain over A 3.9-20x, B 0.94-2.3x.
- size: a window of thousands of numbers; use: speed counts: **D** (`boringssl-090`). Gain over A 7.9-34x, B 6.3-52x, C 1.19-1.88x.
  - If memory is tight: **C** (`boringssl-090`). Gain over A 6.6-22x, B 5.3-34x.
- use: the memory for each session counts (fewest bytes): **B** (`boringssl-128`). Gain over C 1.50-1.98x, D 33-63x.
- Anything else: **C** (`boringssl-090`), the best over all measured cases without special needs.

## Notes

- Mark a number only after the packet has passed its check, or a forged packet can block a real one.
