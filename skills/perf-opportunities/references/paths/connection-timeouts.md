# Connection timeouts

Problem: Keep a timeout for each of many connections: activity moves the deadline, and each tick reports those that are due.

Search words: idle timeout, timer wheel, lru, timer, linked list

## Versions

- **A**: a deadline in each connection; every tick looks at all of them
- **B**: a tree ordered by deadline
- **C** `meshopt-033`: a heap; a new deadline adds an entry, the old one is dropped when it comes to the top
- **D** `aeron-009` + `libuv-002`: a heap in which each timer knows its place and is moved
- **E** `h2o-006`: levels of wheels with 64 slots each
- **F** `aeron-009`: one wheel with a slot for each tick. Not if a timeout can be as long as the wheel has slots, one for each tick, or longer.
- **G** `nginx-028` + `aeron-009` + `libuv-002`: the heap with places, but a deadline set less than a quarter of the limit ago stays as it is. Not exact.
- **H** `h2o-006`: one linked list in the order of arrival (only if all timeouts are equally long)

## Go straight to

- size: up to about 64 timers; shape: all timeouts equally long: **G** (`nginx-028` + `aeron-009` + `libuv-002`). Gain over A 2.1-3.5x, B 7.5-30x, C 9.6-15x, D 3.4-5.9x, E 1.69-2.3x, F 0.96-1.53x, H 1.50-1.64x.
  - If the result must be exact: **F** (`aeron-009`). Gain over A 1.74-2.3x, B 5.4-20x, C 6.4-10x, D 2.3-3.9x, E 1.21-1.76x, H 0.98-1.66x.
    - If a timeout can be as long as the wheel has slots, one for each tick, or longer: **H** (`h2o-006`). Gain over A 1.30-2.3x, B 4.7-20x, C 5.8-10x, D 2.1-3.9x, E 1.06-1.51x.
- size: 4,096 timers or more; shape: all timeouts equally long:
  - Compiled for plain x86-64: **F** (`aeron-009`). Gain over A 5.8-71x, B 25-45x, C 2.6-9.5x, D 3.5-5.0x, E 1.32-4.5x, G 1.22-5.4x, H 1.01-3.4x.
    - If a timeout can be as long as the wheel has slots, one for each tick, or longer: **H** (`h2o-006`). Gain over A 1.70-70x, B 13-24x, C 0.77-5.5x, D 1.45-4.3x, E 1.06-1.33x, G 0.36-5.3x. Slower than C in "4096 timers, 64 active per tick, equal durations" (compiled for plain x86-64), G in "4096 timers, 64 active per tick, equal durations" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **H** (`h2o-006`). Gain over A 4.3-68x, B 24-34x, C 1.99-11x, D 4.0-4.4x, E 1.23-1.86x, F 0.80-2.0x, G 0.95-5.3x. Slower than F in "4096 timers, 64 active per tick, equal durations" (compiled with AVX-512).
- size: about 8 timers; shape: timeouts of different lengths: **A**. Gain over B 4.7-5.1x, C 6.5-6.9x, D 1.84-1.97x, E 1.42-1.50x, F 1.08-1.14x, G 1.26-1.37x.
- size: about 64 timers; shape: timeouts of different lengths:
  - Compiled for plain x86-64: **F** (`aeron-009`). Gain over A 1.38x, B 11x, C 7.9x, D 2.3x, E 1.41x, G 1.41x.
    - If a timeout can be as long as the wheel has slots, one for each tick, or longer: **A**. Gain over B 8.0x, C 5.7x, D 1.66x, E 1.02x, G 1.02x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 8.1x, C 6.3x, D 1.80x, E 1.02x, F 1.89x, G 1.08x.
- size: 4,096 timers or more; shape: timeouts of different lengths: **F** (`aeron-009`). Gain over A 2.0-20x, B 12-18x, C 4.9-10x, D 1.44-5.7x, E 0.81-1.78x, G 0.91-6.0x. Slower than E in "4096 timers, 64 active per tick, mixed durations" (compiled for plain x86-64).
  - If a timeout can be as long as the wheel has slots, one for each tick, or longer: **E** (`h2o-006`). Gain over A 1.56-15x, B 8.2-20x, C 3.8-7.2x, D 1.12-4.0x, G 0.70-4.4x. Slower than G in "4096 timers, 64 active per tick, mixed durations" (compiled with AVX-512).
- Anything else: **E** (`h2o-006`), the best over all measured cases without special needs. Gain over A 0.67-55x. Slower than A in "8 timers, 1 active per tick, mixed durations" (compiled with AVX-512).

## Notes

- See the path `take-expired-fields` if every item must be taken in exactly its millisecond.
- See the path `timeouts-by-coarse-ticks` if a coarse tick is enough and the timeouts fit into one byte.
- See the path `watched-objects-mostly-not-due` if each object comes round after a fixed interval of its own.
- F fires a longer timeout a round too early; if the deadline is stored and tested as well, it can hold longer ones.
- E and F: a deadline that is not after the current tick must be reported at once. In the wheel it would wait for a whole round.
- G: a new deadline that is earlier than the old one must always be set, else the timer fires too late.
- The wheels must be called for every tick; if ticks were missed, go through them one by one.
- C: entries pile up if deadlines move much more often than they run out.
- Not exactly the same result: within the order of timers that are due in the same tick; G also fires early, after three quarters of the limit at the soonest.
