# Requests allowed by several copies

Problem: Several copies of the data each decide alone whether a request over the limit is accepted; work is wasted if only some of them accept it.

Search words: rate limit, quorum, load shedding, replica

## Versions

- **A** `kafka-169`: each copy keeps credits for the key
- **B** `memcached-144`: each copy keeps credits in whole ticks
- **C** `envoy-122`: each copy keeps the time at which the credit is full again
- **D** `scylladb-015`: each copy counts and rejects by chance, with a random number of its own
- **E** `scylladb-015`: the same, but the random number comes from the number of the request, which is the same in all copies

## Go straight to

- rate: a key at five times its limit or more; use: accepted requests that not all copies accept (fewest % not accepted by all): **E** (`scylladb-015`). Gain over A 556-990x, B 556-990x, C 556-990x, D 556-990x.

## Notes

- See the path `requests-allowed-per-key` for one server, and for the time of each question.
- See the path `pace-a-sender` if one sender keeps to a rate.
- Each version keeps the limit in each copy. The difference is only whether the copies choose the same requests.
- The number of the request must not be chosen by the client, or it can pick numbers that are always accepted.
- Not exactly the same result: within the way of counting: A to C let bursts through, D and E reject by chance, so that the limit holds on average.
