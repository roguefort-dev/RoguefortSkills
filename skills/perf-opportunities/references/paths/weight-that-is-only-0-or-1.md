# Weight that is only 0 or 1

Problem: Hold the last input for which a gate was open; the gate is 0 or 1 for each sample.

Search words: sample and hold, latch, audio, blend

## Versions

- **A**: a blend: y = x * g + y * (1 - g)
- **B**: a branch: if the gate is open, y = x
- **C** `pcsx2-222`: a condition chooses between x and y, without a branch
- **D** `ffmpeg-025`: a search finds the next change of the gate; the run up to there is copied or filled in one step

## Go straight to

- shape: the gate changes about every 100 samples or more seldom: **D** (`ffmpeg-025`). Gain over A 8.1-16x, B 3.1-5.7x, C 1.95-4.4x.
- shape: the gate is open for every second sample, at random: **C** (`pcsx2-222`). Gain over A 2.7-4.7x, B 7.0-12x, D 10-17x.
- Anything else: **C** (`pcsx2-222`), the best over all measured cases without special needs. Gain over A 2.7-4.8x.

## Notes

- See the path `one-of-two-signals-by-a-gate` if the gate chooses between two inputs.
- See the path `value-held-until-the-next-event` if the time of the next change is known beforehand.
- An infinite number or a NaN in x spoils A for good, even while the gate is closed; the others never see it.
- Look at the machine code: the compiler may turn C into a branch.
- Not exactly the same result: within the sign of a zero, for finite numbers.
