# Waiting items and a regular flush

Problem: Items gather in a buffer that is sent when it holds 32; so that none waits for ever, a rest is sent after some time, too. Sends and waits are counted in a model.

Search words: timer, tx buffer, drain, batching

## Versions

- **A**: a timer sends what is there at every step, also right after a full buffer went out
- **B** `mesa-140`: every send clears a mark and every step of the timer sets it; the timer sends only if the mark is still set from the step before. Not if no item may wait longer than one step of the timer.
- **C** `mesa-140`: the same mark with a timer that runs twice as often
- **D** `mesa-140`: a rest is sent one step after the last send, whoever caused that
- **E** `pebble-027`: a rest is sent when its oldest item has waited for one step

## Go straight to

- rate: fewer items arrive in a step than the buffer holds; use: number of sends (fewest for 1,000 items): **E** (`pebble-027`). Gain over A 1.12-1.18x, B 1.12-1.18x, C 1.33-2.2x, D 1.12-1.18x.
- rate: more items arrive in a step than the buffer holds; use: number of sends (fewest for 1,000 items): **E** (`pebble-027`). Gain over A 1.05-1.51x, B 1.00x, C 1.00-1.59x, D 1.00x.
- rate: groups larger than the buffer, with long pauses; use: number of sends (fewest for 1,000 items): **B** (`mesa-140`). Gain over A 1.11x, C 1.08x, D 1.05x, E 1.05x.
  - If no item may wait longer than one step of the timer: **D** (`mesa-140`). Gain over A 1.06x, C 1.03x, E 1.00x.
- use: how long an item waits on average (fewest units): **C** (`mesa-140`). Gain over A 0.62-2.0x, B 1.00-2.0x, D 1.00-2.0x, E 1.00-3.3x. Slower than A in "40 at once, now and then: mean wait" (compiled for plain x86-64).

## Notes

- See the path `flush-at-least-every-few-steps` if the steps are counted by the program and others ask for a flush as well.
- See the path `when-to-flush-messages` if messages are sent over a stream: there the ways were timed.
- See the path `burst-flush-limit` if messages come in bursts and only their number decides.
- Counted in a model, no time was measured. The cost of reading the clock is not part of it: D and E need the time at each look, B and C only a mark.
- The longest wait is about one step of the timer of A in A, C, D and E, and up to two in B.
- Not exactly the same result: within the moment at which an item is sent; all items go in order.
