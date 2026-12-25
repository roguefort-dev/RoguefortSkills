# Requests allowed per key

Problem: Allow each key a given number of requests per second and reject the rest.

Search words: rate limit, token bucket, sliding window, throttle, sharded

## Versions

- **A**: the times of the requests of the last second are kept for each key
- **B** `kafka-169`: credits for each key, filled up by the time that has passed
- **C** `memcached-144`: the same with whole ticks and whole numbers
- **D** `envoy-122`: one time for each key: when its credit will be full again
- **E** `envoy-122`: the same time in a table of fixed size with 8 places for a key; a key whose time has passed makes room. Not if every key must be limited, even when strangers send very many keys.
- **F** `scylladb-015`: a small table of counts that are halved each second; above the limit a random number decides. Not if every key must be limited, even when strangers send very many keys.
- **G** `scylladb-015` + `scylladb-027`: the same, but a count is aged when it is used, so there is no pause. Not if every key must be limited, even when strangers send very many keys.

## Go straight to

- size: about 10,000 keys: **D** (`envoy-122`). Gain over A 4.1-4.3x, B 1.45-1.62x, C 1.48-1.50x, E 1.90-1.97x, F 1.89-1.94x, G 2.1-2.2x.
- size: millions of keys: **E** (`envoy-122`). Gain over A 4.5-5.0x, B 2.1-2.3x, C 2.3-2.5x, D 1.86-2.2x, F 1.15-1.27x, G 1.42-1.57x.
  - If every key must be limited, even when strangers send very many keys: **D** (`envoy-122`). Gain over A 2.1-2.7x, B 1.08-1.12x, C 1.17-1.23x.
- Anything else: **D** (`envoy-122`), the best over all measured cases without special needs. Gain over A 2.1-4.3x.

## Notes

- See the path `requests-allowed-by-several-copies` if several servers decide about the same requests.
- See the path `limit-distinct-keys` if the number of different keys is limited.
- See the path `pace-a-sender` if one sender keeps to a rate.
- See the path `pace-senders-on-several-threads` if one limit holds for all threads together.
- In E to G a key passes without a count if all 8 places are taken. Somebody who can choose keys can fill the places of one group; mix a secret number into the hash.
- A to D here keep each key for ever; keys whose time has passed must be thrown out now and then, which was not timed.
- The time must never go backwards.
- In F and G a key that was quiet before can send twice its limit at once before chance starts to reject.
- The tables of E to G must have room for all keys whose time or count has not run out. Here most of the millions of keys came less than once a second.
- Not exactly the same result: within the way of counting: only A looks at exactly one second. B to E let a burst through at once and then the limit on average; F and G reject by chance above the limit, so that it holds on average.
