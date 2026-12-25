# Background work beside requests

Problem: Background work is done in small pieces with pauses, so that it takes a given share of the time (here 1%).

Search words: throttle, sleep, duty cycle, backoff, idle

## Versions

- **A**: a fixed pause after each piece, right for pieces of 10 us
- **B** `dragonfly-099`: each piece is timed, and the pause is a multiple of its time
- **C** `dragonfly-099`: the same; several short pieces are joined, and a sleep that lasts too long is taken off the next one
- **D** `memcached-099`: the pause is short while there is progress and grows without it
- **E** `filament-073`: a budget: at most 0.1 ms of work in every 10 ms
- **F**: one piece is timed in advance, then a batch of pieces and one long pause follow

## Go straight to

- shape: all pieces cost the same (fewest factor): **C** (`dragonfly-099`). Gain over A 1.02-10x, B 1.02-1.25x, D 1.38-6.8x, E 1.00x, F 1.00-1.03x.
- shape: the cost of the pieces changes (fewest factor): **B** (`dragonfly-099`). Gain over A 13-33x, C 1.00x, D 51-79x, E 4.1-9.2x, F 16-34x.
- use: the timer sleeps far longer than asked for (fewest factor): **C** (`dragonfly-099`). Gain over A 2.0x, B 2.0x, D 1.00x, E 1.10x, F 1.13x.
- use: the clock moves in steps of 1 ms (fewest factor): **A**. Gain over B 1.04x, C 6.2x, D 6.6x, E 4.8x, F 8.7x.

## Notes

- This is a counted model. The figure tells how far the share of time is from the aim, whether above or below.
- With a coarse clock most pieces seem to take no time: time several pieces together.
- Not exactly the same result: within the share of time that the work takes.
