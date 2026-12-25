# One reading of a clock

Problem: Read the time that has passed since some moment, on Windows.

Search words: queryperformancecounter, rdtsc, tick count, conversion

## Versions

- **A**: the counter of system ticks is read. Not exact.
- **B** `curl-165`: the fine clock that never goes back is read

## Go straight to

- size: any: **A**. Gain over B 23x.
  - If the result must be exact: **B** (`curl-165`).

## Notes

- See the path `clock-for-each-item` if many items are compared with the present time.
- See the path `present-time-for-many-threads` if many threads need the time at every step.
- See the path `time-between-two-events` for how much the choice of the clock costs at different rates of events.
- With A, work that ends within one step seems to take no time at all: do not divide by it.
- Not exactly the same result: within the step of the clock: A moves on only about every 16 ms.
