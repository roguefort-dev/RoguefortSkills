# Optional work while a program starts

Problem: Optional work, such as better code or merging, appears while a program starts; choose when to do it.

Search words: startup, idle, timer, delay

## Versions

- **A**: each piece of optional work starts at once, on a thread of its own
- **B** `kafka-043`: optional work starts when no new piece has come for a while. Not if new optional work can arrive without end.
- **C** `kafka-043`: the same, but it waits at most a fixed time
- **D** `redis-026`: optional work gets 1 ms in every 10
- **E** `kafka-033`: optional work starts only while a core is free. Not if no core gets free for a long time and the optional work must be done at some time.

## Go straight to

- use: the time until the program is ready counts; threads: a core stays free during the start: **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x.
- use: the time until the program is ready counts; threads: the start needs every core: **D** (`redis-026`). Gain over A 1.24-1.99x, B 0.95-0.98x, C 1.13-1.47x, E 0.95-0.98x.
- Anything else: **D** (`redis-026`), the best over all measured cases without special needs. Gain over A 1.00-1.99x.

## Notes

- Nothing was timed: the figures come from a model. Assumed: 3 seconds of start work, a new piece of 2 ms about every 3 ms while the program starts, a loss of 5 of 100 when more threads run than cores, and a start that does not get faster by optional work that is done.
- D left most of the optional work undone at the end of the measurement, even with a free core. E did none of it where the program kept every core busy.
- If the program runs faster once the optional work is done, waiting has a price after the start; C limits it.
- Not exactly the same result: within the time at which optional work is done.
