# Clock of two simulated parts

Problem: Simulate two parts with clocks of their own; the first one reads the state of the second only at some ticks.

Search words: emulation, scheduler, synchronization, catch-up, event

## Versions

- **A**: the second part is brought up to date after every tick
- **B** `ares-087`: it is brought up to date after every 8 ticks and before each read
- **C** `ares-087`: after every 64 ticks and before each read
- **D** `pcsx2-279`: only before each read. Not if nobody can say in advance when the first part reads the second.

## Go straight to

- rate: a read about every 20 ticks: **D** (`pcsx2-279`). Gain over A 6.7-7.1x, B 1.86-1.88x, C 1.14-1.15x.
  - If nobody can say in advance when the first part reads the second: **C** (`ares-087`). Gain over A 5.9-6.2x, B 1.63-1.64x.
- rate: a read about every 200 ticks or less often: **C** (`ares-087`). Gain over A 8.1-8.8x, B 1.85-1.90x, D 1.04-1.06x.
- Anything else: **C** (`ares-087`), the best over all measured cases without special needs. Gain over A 5.9-8.8x.

## Notes

- See the path `steps-of-two-parts-in-turn` if the parts need each other at every step.
- See the path `ticks-asked-for-now-and-then` if only the number of ticks is asked, and it follows from the main clock by a product and a division.
- The versions are equal only if the second part never changes the first one by itself. If it can raise an interrupt, bring it up to date at the tick of its next one.
