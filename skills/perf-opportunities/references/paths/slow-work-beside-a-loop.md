# Slow work beside a loop

Problem: A loop with a fixed time for each round needs programs that must be compiled first, each when it is first asked for.

Search words: async compile, shader, stutter, pipeline cache, fallback

## Versions

- **A**: the loop compiles what is missing and waits for it
- **B** `bevy-135`: compiled on another thread; an item whose program is not ready is left out. Not if no item may be missing from a round. Needs several free threads.
- **C** `dolphin-217`: compiled on another thread; until then a slower general program, made beforehand, does the item. Not if there is no general program that can stand in for all. Needs several free threads.
- **D** `ppsspp-179`: compiled on another thread behind a promise; the loop waits for it where it is used, two rounds later. Not if no item may be missing from a round. Needs several free threads.

## Go straight to

- use: the longest round counts: **B** (`bevy-135`). Gain over A 329x, C 1.42x, D 164x.
  - If no item may be missing from a round: **C** (`dolphin-217`). Gain over A 232x.
    - If there is no general program that can stand in for all: **A**.

## Notes

- See the path `system-statistics-read-in-a-loop` if the slow work is a question to the system that comes again and again.
- Worked out with a model with assumed times, not measured.
- Keep an error as a result too, or a program that cannot be compiled is started again in each round.
- D helps only if the use comes later than the time to compile; a program that is used at once is waited for as in A.
- Not exactly the same result: within what is shown until a program is ready: B leaves its item out, C shows it with a general program, D leaves it out for two rounds and then waits.
