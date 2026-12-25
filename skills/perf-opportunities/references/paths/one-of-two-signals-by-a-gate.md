# One of two signals by a gate

Problem: Write one of two signals for each sample; a gate of 0 or 1 chooses.

Search words: blend, select

## Versions

- **A**: a blend of both: a * (1 - g) + b * g
- **B** `aeron-017`: a branch: only the signal that is wanted is computed
- **C** `pcsx2-222` + `duckdb-095`: both are computed; the comparison becomes a mask that selects the bits of one
- **D** `ffmpeg-025`: a search finds the next change of the gate; one loop computes one signal up to there

## Go straight to

- use: both signals are stored: **A**. Gain over B 5.3-42x, C 1.00-1.03x, D 1.08-62x.
- use: a signal costs a division and two roots; shape: the gate changes about every 100 samples or more seldom: **D** (`ffmpeg-025`). Gain over A 1.33-1.85x, B 3.7-6.7x, C 1.33-1.86x.
- use: a signal costs a division and two roots; shape: the gate changes at random with every second sample: **A**. Gain over B 3.2-7.0x, C 1.00x, D 3.5-7.3x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `weight-that-is-only-0-or-1` if the last value is held while the gate is closed.
- With an infinite number or a NaN in the signal that is not wanted, A gives NaN; the others do not.
- A, C and D were written with vector instructions, 4 lanes in the plain build and 16 with AVX-512; B takes one sample at a time. Look at the machine code: left to the compiler, C took more than 3 times as long as A with stored signals.
- A and C took the same time. C is also right for infinite numbers.
- Not exactly the same result: within the sign of a zero, for finite numbers.
