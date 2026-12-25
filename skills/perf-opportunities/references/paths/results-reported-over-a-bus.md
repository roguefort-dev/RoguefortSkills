# Results reported over a bus

Problem: A device writes small results into the memory of the host, four of which fill a cache line; costs are those of a model.

Search words: interrupt moderation, completion queue, pcie, dma

## Versions

- **A**: each result goes at once, in a transfer of its own
- **B** `aeron-028`: when the bus is free, all results that are there go together, up to a full line
- **C** `nginx-018`: a line goes when it is full or its first result is 2 us old. Not if no result may be held back on purpose.
- **D** `nginx-018`: a line goes when it is full or its first result is 16 us old. Not if no result may be held back on purpose.

## Go straight to

- use: how soon results arrive (fewest model ns): **B** (`aeron-028`). Gain over A 1.00-33x, C 1.44-26x, D 1.45-201x.
- use: how long the bus is taken; rate: up to about a million results a second (fewest model ns): **D** (`nginx-018`). Gain over A 2.8-8.0x, B 2.8-8.0x, C 1.19-2.4x.
  - If no result may be held back on purpose: **B** (`aeron-028`). Gain over A 1.00-1.25x.
- use: how long the bus is taken; rate: ten million results a second (fewest model ns): **D** (`nginx-018`). Gain over A 8.0x, B 4.7-6.4x, C 1.00-1.01x.
  - If no result may be held back on purpose: **B** (`aeron-028`). Gain over A 1.25-1.69x.

## Notes

- See the path `when-to-flush-messages` if a program sends messages over a stream: there the ways were timed.
- A counted model, no time was measured. Assumed are 40 ns of the bus for a full line and 80 ns for a part of one.
- B saves bus time only when results come faster than the bus takes them, or in bursts.
- If the timer of C or D is never set, a line goes only when it is full: at a low rate results then lie there for a very long time, and the last ones for ever.
- Not exactly the same result: within the moment at which a result arrives.
