# Time between two events

Problem: Take a reading of a clock at every event that later only serves for the time between two events.

Search words: rdtsc, clock_gettime, monotonic, vdso, profiling

## Versions

- **A**: the system is asked for the time of day
- **B** `redis-128`: the system is asked for its counter that only goes forward
- **C** `redis-128`: the ticks of the processor are read; they are turned into time only when somebody looks at the result. Not if the ticks of the processor do not run evenly (old processors, some virtual machines, sleep).

## Go straight to

- rate: events back to back: **C** (`redis-128`). Gain over A 3.7x, B 2.3x.
  - If the ticks of the processor do not run evenly (old processors, some virtual machines, sleep): **B** (`redis-128`). Gain over A 1.59x.
- rate: an event every 100 ns: **B** (`redis-128`). Gain over A 1.09-1.10x, C 0.94x.
- rate: an event every 2 us or more seldom: **A**. Gain over B 0.99-1.00x, C 0.99-1.00x.
- Anything else: **B** (`redis-128`), the best over all measured cases without special needs. Gain over A 1.00-1.59x.

## Notes

- See the path `wall-clock-asked-often` if the time of day is needed.
- See the path `ticks-to-microseconds` for the conversion of the ticks.
- See the path `one-reading-of-a-clock` for more clocks of Windows and their steps.
- The time of day can be set back while the program runs; a duration made from it is then wrong. Take B or C also where they save no time.
- The conversion of the ticks is not part of the times of C.
- Not exactly the same result: within the unit of the clock.
