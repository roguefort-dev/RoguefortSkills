# System statistics read in a loop

Problem: A loop with a fixed time for each round shows a value (memory, load) that takes a slow call to the system.

Search words: polling, refresh, vdso, background, ttl

## Versions

- **A**: the loop makes the call in each round
- **B**: the loop makes the call once a second and keeps the value. Not if the value must be new in each round.
- **C** `bevy-158`: a background task makes the call once a second and publishes the value; the loop reads the last one. Not if the value must be new in each round. Needs several free threads.

## Go straight to

- use: the longest round counts: **C** (`bevy-158`). Gain over A 4.8x, B 4.8x.
  - If the value must be new in each round: **A**.

## Notes

- See the path `slow-work-beside-a-loop` if the slow work is a program that is compiled when it is first needed.
- Worked out with a model with assumed times. A measurement with short rounds and slow work now and then showed the same: with the work on another thread the longest round stays close to a round without it.
- Start the next call only when the last one has finished, or slow calls pile up.
- C has no value until the first call has finished.
- Not exactly the same result: within the age of the value: A has a new one in each round, B and C one that is up to about a second old.
