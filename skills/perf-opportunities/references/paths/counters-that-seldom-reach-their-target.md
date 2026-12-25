# Counters that seldom reach their target

Problem: Move several counters on after each small step, and act when one reaches its target or overflows.

Search words: event, countdown, emulation, timer

## Versions

- **A**: every counter is moved on and checked for target, overflow and signals after each step
- **B** `duckstation-312`: for each counter: store the new value and leave if neither target nor overflow is crossed
- **C** `duckstation-312`: the same with one test for all counters together
- **D** `dolphin-325`: the ticks to the nearest event of any counter are counted down; the counters are settled when it ends or when one is read

## Go straight to

- rate: an event at most once in 100 steps: **D** (`dolphin-325`). Gain over A 2.6-61x, B 2.7-7.8x, C 2.8-5.3x.
- rate: an event in every third step; use: the work behind the tests is a few comparisons: **A**. Gain over B 1.13-1.16x, C 1.19-1.29x, D 1.22-1.39x.
- rate: an event in every third step; use: dear work behind the tests: **C** (`duckstation-312`). Gain over A 2.2x, B 1.05-1.08x, D 1.00-1.03x.
- Anything else: **D** (`dolphin-325`), the best over all measured cases without special needs. Gain over A 0.72-61x. Slower than A in "target in every third step, a counter read every 16 steps" (compiled for plain x86-64).

## Notes

- See the path `many-rates-from-one-clock` if all counters move by one at each tick of a common clock.
- In D the count must be made anew when a target, a speed or a counter is written.
- The dear work of the program finds the most urgent of 32 signal sources. A does it after each step, the others only after an event.
