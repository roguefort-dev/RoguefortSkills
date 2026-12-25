# Start of random lanes

Problem: Give each of four random generators that run side by side its first state.

Search words: xoshiro, seed, splitmix, jump

## Versions

- **A** `highway-080`: one seed; each further lane starts where a jump of the first generator leads, so the lanes can never overlap
- **B** `highway-080`: each lane gets a seed of its own from a small mixing function. Not exact.

## Go straight to

- size: any: **B** (`highway-080`). Gain over A 121-124x.
  - If the result must be exact: **A** (`highway-080`).

## Notes

- See the path `noise-added-to-rows` if the numbers themselves take the time.
- In B two lanes can overlap, but the chance is tiny. A excludes it.
- The table for the jump of A is made once and is not part of the times.
- Not exactly the same result: within other random numbers.
