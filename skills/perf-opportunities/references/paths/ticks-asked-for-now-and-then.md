# Ticks asked for now and then

Problem: The ticks of a device clock follow from the time of a main clock, and somebody asks for them only now and then.

Search words: emulation, catch-up, scheduler

## Versions

- **A** `snes9x-115`: the cycles since the last question are summed up; a question multiplies them, adds the remainder and divides in 64 bits
- **B** `dolphin-227`: only the total time is kept; a question multiplies it by the ratio and divides in 128 bits

## Go straight to

- size: any: **A** (`snes9x-115`). Gain over B 0.81-1.30x. Slower than B in "steps of 1 to 5,000 cycles, about a tick for each cycle, ratio not known while compiling, asked at every 64th step" (compiled for plain x86-64). About equally fast: which one is ahead changes with the build.

## Notes

- See the path `ticks-of-one-clock-in-another` if the ticks are needed after every step.
- See the path `clock-of-two-simulated-parts` if the second part does work of its own at each tick, not only counting.
- The two were about equally fast: neither was ahead in both builds. Take B if the total time is kept anyway, A if the numbers must stay within 64 bits.
- Measured with a question at every 64th step; nothing is worked out at the steps between.
- A needs the cycles between two questions times the numerator to fit into 64 bits.
