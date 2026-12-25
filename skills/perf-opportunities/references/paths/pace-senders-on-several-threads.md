# Pace senders on several threads

Problem: Several threads ask one limiter whether they may send now.

Search words: token bucket, rate limit, compare-and-swap, throttle

## Versions

- **A**: a lock around a list of the last sends
- **B** `envoy-122`: a lock around one stored time, which each send moves ahead
- **C** `envoy-122`: the stored time is one atomic number, moved ahead by compare and swap

## Go straight to

- threads: 2; hits: most calls are refused: **C** (`envoy-122`). Gain over A 9.6-11x, B 4.1-4.5x.
- threads: 8; hits: most calls are refused: **C** (`envoy-122`). Gain over A 30-32x, B 15x.
- Anything else: **C** (`envoy-122`), the best over all measured cases without special needs. Gain over A 9.6-32x.

## Notes

- See the path `pace-a-sender` if each limiter is used by one thread.
- See the path `requests-allowed-per-key` if each user, address or key has a limit of its own.
- All threads must read the same clock. With very many calls a limiter for each thread avoids the shared cache line, at the price of an exact total.
- The answer "no" costs C only a read. If the answer is nearly always yes, every call moves the shared number, and the lead of C can be smaller; that was not measured.
- A also keeps the latest time in a second shared number, because its list needs times that never go back.
- Not exactly the same result: within rounding of the times.
