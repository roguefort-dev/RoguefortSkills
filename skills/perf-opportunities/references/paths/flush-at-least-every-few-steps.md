# Flush at least every few steps

Problem: Work must be flushed after at most 20 steps, and also when somebody asks for it.

Search words: coalesce, timer

## Versions

- **A**: a flush at every 20th step of a counter that knows nothing of the other flushes
- **B** `mesa-140`: the steps are counted from the last flush, whoever asked for it
- **C** `h2o-022`: a flush only when somebody asks for one. Not if a flush must come after a fixed number of steps.
- **D** `nats-033`: a request waits up to 3 steps, so that the next one shares its flush. Not if a request must be served at once.

## Go straight to

- rate: somebody asks less often than every few steps (fewest units): **C** (`h2o-022`). Gain over A 1.12-1.15x, B 1.00-1.15x, D 1.00-1.15x.
  - If a flush must come after a fixed number of steps: **D** (`nats-033`). Gain over A 1.00-1.12x, B 1.00-1.09x.
    - If a request must be served at once: **B** (`mesa-140`). Gain over A 1.00-1.12x.
- rate: somebody asks every few steps (fewest units): **D** (`nats-033`). Gain over A 1.30x, B 1.23x, C 1.22x.
  - If a request must be served at once: **B** (`mesa-140`). Gain over A 1.06x, C 1.00x.

## Notes

- See the path `waiting-items-and-a-regular-flush` if a timer empties a buffer that also goes when it is full.
- The costs come from a counted model in which a flush costs three steps.
- Not exactly the same result: within the moment of the flushes: C has no limit of steps, D lets a request wait a few steps.
