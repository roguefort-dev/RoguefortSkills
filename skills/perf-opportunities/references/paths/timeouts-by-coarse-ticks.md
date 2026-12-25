# Timeouts by coarse ticks

Problem: Keep one timeout for each connection, set it again whenever the connection is active, and find in each coarse tick of a timer those that have expired.

Search words: timer wheel, linked list, lru

## Versions

- **A**: each connection holds the ticks that are left; in each tick 1 is taken from all of them
- **B** `mgba-078`: each connection holds the tick of its end as one byte, counted round and round; in each tick all of them are compared with the present tick
- **C**: the ticks that are left stand side by side in an array of bytes, apart from the connections
- **D** `mgba-078`: the ticks of the end stand side by side in an array of bytes, apart from the connections
- **E** `mgba-078`: each connection holds the tick of its end as a number that never starts again at 0
- **F** `aeron-009`: a ring of lists, one for each tick; setting a timeout moves the connection to another list, and a tick empties one list
- **G** `h2o-006`: one list in the order of activity; an active connection moves to the end, and a tick looks only at the front. Not if the connections have timeouts of different length.

## Go straight to

- size: about 100 connections; use: all timeouts are equally long: **C**. Gain over A 2.3-2.4x, B 1.82-2.4x, D 1.03-1.08x, E 2.3-2.4x, F 1.31-1.41x, G 1.09-1.18x.
- size: about 100 connections; use: timeouts of different length: **F** (`aeron-009`). Gain over A 1.19-1.22x, B 1.06-1.29x, C 1.03-1.07x, D 1.15-1.21x, E 1.20-1.21x.
- size: about 10,000 connections; hits: about 1 in 1,000 is active in a tick: **F** (`aeron-009`). Gain over A 4.5-11x, B 3.4-8.4x, C 2.4-3.3x, D 2.2-3.1x, E 3.8-9.0x, G 0.79-0.90x. Slower than G in "10000 connections, 10 active a tick, equal times, ns per tick" (compiled with AVX-512).
- size: about 300,000 connections; hits: about 1 in 100 is active in a tick: **C**. Gain over A 3.9-13x, B 2.8-8.8x, D 1.06-1.09x, E 2.7-8.5x, F 1.41-1.68x, G 1.59-1.60x.
- size: about 10,000 connections; hits: about 1 in 10 is active in a tick; use: all timeouts are equally long: **D** (`mgba-078`). Gain over A 3.1x, B 2.3-2.5x, C 1.03-1.28x, E 2.2-2.4x, F 1.61-2.1x, G 1.57-1.70x.
- size: about 10,000 connections; hits: about 1 in 10 is active in a tick; use: timeouts of different length: **C**. Gain over A 1.58-1.60x, B 1.41-1.45x, D 1.01-1.06x, E 1.40-1.41x, F 0.99-1.08x.
- Anything else: **F** (`aeron-009`), the best over all measured cases without special needs. Gain over A 1.19-11x.

## Notes

- See the path `connection-timeouts` if a tree or a heap is in question, or a deadline may be moved less often than the connection is active.
- See the path `take-expired-fields` if every item must be taken in exactly its millisecond.
- See the path `watched-objects-mostly-not-due` if each object is checked again and again at an interval of its own.
- The timeouts were 120 ticks, or 1 to 200 mixed. A byte holds up to 240 ticks here; for longer timeouts take wider numbers or a coarser tick.
- In C and D the timeout stands apart from the connection. Setting it touches one more cache line for each active connection.
- In F and G an active connection writes to its neighbours in the list, wherever they lie. The more connections are active in a tick, the less they gain.
- Measured with the thread on one core, and with 10,000 connections in four places of the memory, of which the best counts. Without both, versions changed places from run to run where 1 in 10 connections was active.
- Not exactly the same result: within the order of the connections that expire in the same tick.
