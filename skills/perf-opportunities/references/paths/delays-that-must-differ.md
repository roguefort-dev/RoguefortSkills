# Delays that must differ

Problem: Give each waiting thread a delay from a small range, so that they do not all wake up together.

Search words: jitter, random, thundering herd, backoff

## Versions

- **A**: one random generator behind a lock
- **B** `envoy-098`: a shared counter, its remainder by the range
- **C** `envoy-098`: a shared counter whose number goes through a mixing function
- **D** `envoy-098`: a shared counter times the golden ratio, the high part taken
- **E** `haproxy-132`: a random generator for each thread
- **F** `jemalloc-011`: one shared word with a multiply-and-add step, high bits taken, drawn again if out of range
- **G** `jemalloc-011` + `haproxy-132`: the same step on a word for each thread

## Go straight to

- threads: one draws at a time; use: the time of a draw counts: **B** (`envoy-098`). Gain over A 2.2-2.5x, C 1.49-1.84x, D 1.08x, E 0.95-1.69x, F 3.9-4.3x, G 3.1-3.8x.
- threads: many draw at once; use: the time of a draw counts: **E** (`haproxy-132`). Gain over A 68-71x, B 14-15x, C 14-17x, D 14-16x, F 93-101x, G 1.35-2.2x.
- use: few wake-ups in the same millisecond count; hits: every draw is waited for (fewest waiters): **B** (`envoy-098`). Gain over A 2.1-3.7x, C 2.1-3.7x, D 1.21-2.0x, E 2.1-3.7x, F 2.1-3.7x, G 2.1-3.7x.
- use: few wake-ups in the same millisecond count; hits: many draws are not waited for (fewest waiters): **D** (`envoy-098`). Gain over A 1.22-1.25x, B 2.7-4.8x, C 1.22-1.25x, E 1.22-1.25x, F 1.21-1.25x, G 1.22-1.25x.
- Anything else: **E** (`haproxy-132`), the best over all measured cases without special needs. Gain over A 1.46-71x.

## Notes

- The plain counter spreads best only if every draw is waited for; if every 8th one waits and the range is a multiple of 8, they meet at a few delays.
- Give each thread another start value, or all threads get the same delays. Many small generators must not start with zero: they stay there.
- Not for secrets: all these numbers can be guessed.
- Not exactly the same result: within the delays themselves: every version takes them from the same range, but spreads them differently.
