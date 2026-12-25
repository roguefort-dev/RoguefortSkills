# Time spent in short work

Problem: Find out how much time all pieces of one kind of work take together.

Search words: metrics, statistics, relaxed, instrumentation, rdtsc

## Versions

- **A**: the clock of the system is read before and after each piece
- **B** `postgresql-215`: the cycle counter of the processor is read before and after each piece. Not if the processor has no counter of cycles that runs at a constant rate.
- **C**: one reading of the clock ends a piece and starts the next one. Not if work of another kind lies between the pieces and must not be counted.
- **D**: only one piece in 64 is timed, and the sum is multiplied by 64. Not if pieces are few, or the time of each single piece is needed.
- **E** `pcsx2-243`: the system is asked once at the start and once at the end for the time that this thread ran. Not if the thread does other work too.

## Go straight to

- size: pieces of about 5 ns: **E** (`pcsx2-243`). Gain over A 11-12x, B 3.2-3.3x, C 6.1x, D 1.10-1.11x.
  - If the thread does other work too: **D**. Gain over A 10x, B 2.9x, C 5.5-5.6x.
    - If pieces are few, or the time of each single piece is needed: **B** (`postgresql-215`). Gain over A 3.5x, C 1.87-1.89x.
      - If the processor has no counter of cycles that runs at a constant rate: **C**. Gain over A 1.88-1.89x.
        - If work of another kind lies between the pieces and must not be counted: **A**.
- size: pieces of about 60 ns: **B** (`postgresql-215`). Gain over A 1.63-1.65x, C 1.24-1.25x, D 1.00-1.01x, E 1.00-1.01x.
  - If the processor has no counter of cycles that runs at a constant rate: **D**. Gain over A 1.63-1.64x, C 1.23-1.25x, E 1.00x.
    - If pieces are few, or the time of each single piece is needed: **E** (`pcsx2-243`). Gain over A 1.63-1.64x, C 1.23-1.25x.
      - If the thread does other work too: **C**. Gain over A 1.30-1.33x.
        - If work of another kind lies between the pieces and must not be counted: **A**.
- size: pieces of about 1 us or longer: **A**. Gain over B 0.96x, C 0.98x, D 0.96x, E 0.96-0.97x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `time-shares-of-short-sections` if several kinds of short work follow each other and only their shares are wanted.
- See the path `waits-for-a-lock-measured` if the work is taking a lock.
- See the path `count-in-many-threads` if the times are there, and adding them to counters that threads share is what costs.
- See the path `load-of-a-polling-loop` if many calls find no work and the share of useful time is wanted.
- If only the number of pieces is wanted, count them and read no clock (`postgresql-215`): that took no measurable time.
- The cycle counter gives cycles, not nanoseconds: compare it with the clock once at the start of the program. Around very short pieces the processor can move instructions past the reading.
- One reading of the clock took about 20 ns here (Windows). On another system measure it first.
- Not exactly the same result: within the accuracy of the clock.
