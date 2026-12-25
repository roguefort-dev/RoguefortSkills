# Slot states at every position

Problem: Write down the values of all slots at every position of a program, so that the state at any position can be read later.

Search words: snapshot, persistent, debug info

## Versions

- **A**: all slots are written at each position. Takes more memory.
- **B** `luajit-017`: only slots that differ from the position before are written, as pairs of slot and value; one slot is searched backwards from position to position, a whole state is made forwards from the first one
- **C** `luajit-017` + `mesen2-103`: the same, with the full state at every 32nd position
- **D** `luajit-017` + `mesen2-103`: the slots that differ from the last full state are written, with the distance to it; a new full state is written when that list gets as long as a full state
- **E** `mesen2-103`: the state is joined by XOR with the full state at the last 32nd position, and runs of zeros are stored as counts

## Go straight to

- use: states are read often: **A**. Gain over B 16-997x, C 4.4-74x, D 1.50-14x, E 1.96-28x.
  - If memory is tight: **D** (`luajit-017` + `mesen2-103`). Gain over B 3.6-458x, C 0.84-6.4x, E 0.86-5.2x. Slower than C in "300 positions, 300 slots, 1 to 3 change: whole state read" (compiled with AVX-512), E in "300 positions, 300 slots, 1 to 3 change: one slot read" (compiled with AVX-512).
- use: states are written often and hardly ever read: **A**. Gain over B 4.0-35x, C 3.9-35x, D 3.3-49x, E 9.8-44x.
  - If memory is tight: **B** (`luajit-017`). Gain over C 0.83-1.41x, D 0.75-2.5x, E 1.24-3.8x. Slower than C in "300 positions, 300 slots, a third changes: written" (compiled for plain x86-64), D in "6,000 positions, 100 slots, always the same 4 change: written" (compiled for plain x86-64).
- use: the bytes in memory count (fewest bytes): **B** (`luajit-017`). Gain over A 2.2-47x, C 1.05-2.4x, D 1.99-26x, E 2.7-9.3x. But reading walks back over many positions; C takes a little more and is read much faster.
- Anything else: **D** (`luajit-017` + `mesen2-103`), the best over all measured cases without special needs. Gain over A 0.02-0.67x. Slower than A in "300 positions, 300 slots, a third changes: written" (compiled with AVX-512).

## Notes

- Values, slot numbers and distances have 16 bits each: start a new full state before a distance gets longer.
- Measured with 12 to 300 slots. From one position to the next 1 to 3 slots changed, or one of the same four, or about a third of all. With 12 slots A takes only about twice the memory of B.
- Test that every position gives back its exact state: a slot left out by mistake shows up only much later.
