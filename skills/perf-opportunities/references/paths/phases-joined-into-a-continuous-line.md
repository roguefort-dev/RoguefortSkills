# Phases joined into a continuous line

Problem: Phases between -pi and pi are joined into a continuous line: whole turns are added until each lies within half a turn of the one before.

Search words: phase unwrap, unwrap, running sum, rounding, floor

## Versions

- **A**: loops add or take off one turn until the distance to the result before fits
- **B** `ffmpeg-116`: a test, and if the distance is too large, it is divided by a turn and rounded
- **C** `csound-011`: the distance between two input phases gets at most one correction; the distances are added up. Not if a phase can lie outside of the range from -pi to pi.
- **D**: the number of turns is counted, and the input phase plus the turns is the result. Not if a phase can lie outside of the range from -pi to pi.
- **E**: a first loop finds the correction of each place, a second adds them up, a third adds the turns; the first and third work on several places at a time. Not if a phase can lie outside of the range from -pi to pi.
- **F** `liquiddsp-040`: phases become 32-bit whole numbers, whose difference wraps by itself. Not exact. Not if a phase can lie outside of the range from -pi to pi.

## Go straight to

- rate: the line rises or falls by many turns: **E**. Gain over A 9.5-927x, B 13-19x, C 1.10-2.7x, D 1.26-1.89x, F 1.24-1.86x.
  - If a phase can lie outside of the range from -pi to pi: **B** (`ffmpeg-116`). Gain over A 0.64-60x. Slower than A in "rows of 1024, slow" (compiled for plain x86-64).
- rate: the line stays within a turn or two: **E**. Gain over A 1.61-6.3x, B 4.6-8.0x, C 1.26-6.3x, D 1.26-1.90x, F 1.24-1.86x.
  - If a phase can lie outside of the range from -pi to pi: **A**. Gain over B 1.07-5.0x.
- size: 64 phases; rate: the line rises by tens of turns: **E**. Gain over A 13-14x, B 12-13x, C 2.1-2.3x, D 1.28-1.40x, F 1.27-1.43x.
  - If a phase can lie outside of the range from -pi to pi:
    - Compiled for plain x86-64: **A**. Gain over B 1.01x.
    - Compiled with AVX-512 allowed: **B** (`ffmpeg-116`). Gain over A 1.11x.
- Anything else: **B** (`ffmpeg-116`), the best over all measured cases without special needs. Gain over A 0.20-60x. Slower than A in "rows of 64, slow" (compiled for plain x86-64).

## Notes

- E takes scratch memory, one whole number for each phase.
- A counts from its own rounded result, so its error grows with the length; D and E do not add up errors.
- A step of exactly half a turn can go either way.
- A never ends for an infinite phase and takes one step for each turn of a very large one. B gives no number for an infinite phase. Test for such phases first.
- After a phase that is not a number, A and B start again at the raw phase, C has no number for all that follow, D and E keep the turns counted so far, and F takes it for phase 0.
- Not exactly the same result: within rounding; F keeps only 32 bits for a turn.
