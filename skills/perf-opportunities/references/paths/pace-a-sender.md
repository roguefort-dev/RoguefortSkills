# Pace a sender

Problem: Decide for each message whether a sender may send now, so that it keeps to a rate with short bursts.

Search words: token bucket, gcra, rate limit, throttle, limiter

## Versions

- **A**: a list of the last sends, from which the used allowance is worked out at each call
- **B** `envoy-122`: one stored time, which each send moves ahead by the time that its bytes need; a send is allowed if it is not too far in the future
- **C** `kafka-169`: a number of credits, filled up at each call by the time since the last one
- **D** `memcached-144`: credits that are filled up only when a whole tick of 1 ms has passed. Not exact.
- **E** `curl-018`: a ring of 8 samples of bytes and times, from which the present rate is worked out. Not exact.

## Go straight to

- hits: one limiter that often says no: **D** (`memcached-144`). Gain over A 33-52x, B 2.6-2.8x, C 8.2-9.0x, E 2.4x.
  - If the result must be exact: **B** (`envoy-122`). Gain over A 13-19x, C 3.0-3.4x.
- hits: one limiter that nearly always says yes: **B** (`envoy-122`). Gain over A 24-51x, C 4.3x, D 1.11-1.13x, E 2.7x.
- size: a thousand limiters or more; hits: they nearly always say yes: **B** (`envoy-122`). Gain over A 13-56x, C 1.15-1.84x, D 1.12-1.18x, E 3.3-11x.
- Anything else: **B** (`envoy-122`), the best over all measured cases without special needs. Gain over A 13-56x.

## Notes

- See the path `pace-senders-on-several-threads` if several threads ask the same limiter.
- See the path `requests-allowed-per-key` if each of many keys has a limit of its own.
- See the path `requests-allowed-by-several-copies` if several copies decide about the same requests.
- Many limiters that often say no were not measured.
- A, C, D and E subtract the last time from the present one, so the clock must never go back. B needs no such rule.
- Not exactly the same result: within rounding of the times; versions marked as approximate let slightly more or less through in a short time.
