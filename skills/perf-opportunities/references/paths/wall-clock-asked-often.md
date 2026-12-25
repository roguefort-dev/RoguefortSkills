# Wall clock asked often

Problem: Note the time of day in microseconds at every event.

Search words: rdtsc, clock_gettime, cached, vdso, calibration

## Versions

- **A**: the system is asked for its precise time at each event
- **B** `aeron-084`: the system is asked for the time that it notes at each tick of its own. Not if a time may not be up to 16 ms old.
- **C** `abseil-028`: the ticks of the processor are read; if more than 1 ms has passed, the system is asked, else the ticks since then are divided by the rate and added. Not if the ticks of the processor do not run evenly (old processors, some virtual machines, sleep).
- **D** `abseil-028` + `mimalloc-028`: the same, but the division is a multiplication and a shift. Not if the ticks of the processor do not run evenly (old processors, some virtual machines, sleep).
- **E** `abseil-028`: the system is asked every 2 seconds; in between base plus ticks times a slope, which is chosen anew each time so that the error fades and the time never jumps. Not if the ticks of the processor do not run evenly (old processors, some virtual machines, sleep).

## Go straight to

- rate: an event every 100 ns or more often: **B** (`aeron-084`). Gain over A 1.14-5.0x, C 0.99-1.35x, D 0.99-1.35x, E 1.00-1.38x.
  - If a time may not be up to 16 ms old: **C** (`abseil-028`). Gain over A 1.15-3.7x, D 0.99-1.01x, E 1.01-1.03x.
    - If the ticks of the processor do not run evenly (old processors, some virtual machines, sleep): **A**.
- rate: an event every 2 us or more seldom: **A**. Gain over B 0.99-1.00x, C 0.99-1.00x, D 0.99-1.00x, E 0.99-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `time-between-two-events` if only durations are needed, not the time of day.
- See the path `ticks-to-microseconds` for the conversion alone.
- See the path `clock-for-each-item` if one reading can serve a whole batch.
- Largest distance from the system clock in 60 ms of looking: B up to 16 ms, C and D 4 us, E 11 us.
- C and D take over the time of the system as it is, so they can go back when it does.
- Back to back a reading costs about 23 ns for A, 4.6 for B and 6.3 for C to E. Measured on Windows; with another system measure A first.
- Not exactly the same result: within the errors that the notes give.
