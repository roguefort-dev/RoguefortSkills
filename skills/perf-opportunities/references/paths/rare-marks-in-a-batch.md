# Rare marks in a batch

Problem: Some items of a batch of 32 carry a mark; for a marked one a lock must be held and the time be known.

Search words: lock avoidance, timestamp, latency sampling, or-reduce

## Versions

- **A**: lock and clock once for each batch, before the marks are looked at
- **B** `haproxy-118`: the marks of all items are joined with OR first; without a mark the batch is done, else as A
- **C**: one pass; the first marked item takes the lock and reads the clock

## Go straight to

- rate: up to 1 marked item in 1,000: **B** (`haproxy-118`). Gain over A 1.26-1.38x, C 1.04-1.11x.
- rate: 1 marked item in 32 or more: **A**. Gain over B 1.20-1.23x, C 0.97-1.00x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 1.00-1.24x.

## Notes

- Nobody else wanted the lock, and the clock was the cycle counter. With a lock that other threads want or a slower clock, A loses more when marks are rare.
- C is never far from the best: take it if the rate of the marks is not known.
- Not exactly the same result: within the moment at which the time is taken: before the batch or at the first marked item.
