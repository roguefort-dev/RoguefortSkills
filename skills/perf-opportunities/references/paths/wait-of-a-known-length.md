# Wait of a known length

Problem: Let a known time pass before the program goes on, for instance after the reset of a device; processor time and delay are counted in a model.

Search words: sleep, busy wait, spin, usleep

## Versions

- **A**: a loop that looks at the clock until the time is over
- **B** `ares-104`: a sleep from 50 us on, the loop for shorter waits. Not if the program must go on at the exact moment.
- **C**: always a sleep. Not if the program must go on at the exact moment.
- **D** `duckstation-117`: a sleep that ends shortly before the time is over (70 us with fine timers, 1.1 ms with coarse ones), then the loop

## Go straight to

- size: waits of up to about 10 us; use: model of the processor time that other threads lose (fewest us): **A**. Gain over B 1.00x, C 0.50-4.9x, D 1.00x. Slower than C in "fine timers, 10 us: processor time" (compiled for plain x86-64).
- size: waits of 50 us or more; use: model of the processor time that other threads lose (fewest us): **B** (`ares-104`). Gain over A 10-200000x, C 1.00x, D 8.4-200x.
  - If the program must go on at the exact moment: **D** (`duckstation-117`). Gain over A 1.00-23164x.
- use: model of how late the program goes on (fewest us): **A**. Gain over B 1.00-51280x, C 1586-51280x, D 0.73-1.54x. Slower than D in "fine timers, 10,000 us: too late" (compiled for plain x86-64).

## Notes

- See the path `sleep-of-a-frame-limiter` if a wait stands in each frame of a program with a picture.
- See the path `sleep-of-one-millisecond` if the steps of the timer on Windows are the problem.
- No time was measured. Assumed are 5 us of processor time for a sleep, 0.03 us for a look at the clock, and a sleep that ends 5 to 60 us late (fine timers) or at the next step of 1 ms (coarse timers).
- Look at the clock after each sleep: the model assumes that none ends too early, but some systems do that.
- Set the limit of B and the margin of D from the lateness of your own system. With coarse timers D sleeps only in waits of several milliseconds.
- Where a thread must not give up its processor (a polling loop, a held lock), only A is possible.
- Not exactly the same result: within the moment at which the wait ends, which is never too early.
