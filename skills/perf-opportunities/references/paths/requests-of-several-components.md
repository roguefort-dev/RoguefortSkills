# Requests of several components

Problem: Several components of a program send requests at the same time, and the line is full at a certain number of requests.

Search words: semaphore, concurrency limit, connection pool, global limit

## Versions

- **A**: each component has a limit of its own, as high as the line allows. Not if the server refuses requests above the limit.
- **B** `nats-104`: one counter is made once and given to all components
- **C** `memcached-089`: the limit is divided evenly among the components

## Go straight to

- use: time counts, and the line slows down above the limit: **B** (`nats-104`). Gain over A 0.97-1.03x, C 1.09-2.7x.

## Notes

- See the path `packages-fetched-and-unpacked` for the order in which the requests are sent.
- Nothing was timed: in the model a request takes 40 to 50 ms, and more than 50 at a time slow each other down evenly. A server that refuses requests above a limit makes A worse than shown.
