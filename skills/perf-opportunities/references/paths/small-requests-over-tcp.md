# Small requests over tcp

Problem: Send a small request with a header and a body over a connection and wait for its answer.

Search words: nagle, delayed ack, writev, coalesce

## Versions

- **A**: header and body are written with one call each, and the connection has its default settings
- **B** `curl-144`: two calls, and the connection sends small pieces without delay (TCP_NODELAY)
- **C**: header and body are put together and written with one call
- **D** `curl-144`: one call, without delay

## Go straight to

- size: any: **D** (`curl-144`). Gain over A 1.50-1.52x, B 1.40-1.41x, C 1.00-1.02x.

## Notes

- See the path `requests-over-kept-connections` for what a new connection costs.
- See the path `one-way-stream-of-small-writes` if nobody waits for an answer.
- See the path `burst-flush-limit` if many messages wait in a queue and nobody waits for an answer to each one.
- C and D took the same time: the setting matters only if a request is written in several pieces.
- Measured between two threads on one machine with Windows. Over a real network the first version can also wait for the delayed answer of the other side, up to a few hundred milliseconds.
