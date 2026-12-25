# Idle connection to take

Problem: Choose an idle connection for the next request from a pool that closes connections which were idle for some time.

Search words: lifo, keep-alive, connection pool

## Versions

- **A**: the connection that has been idle for the longest time
- **B** `varnish-111`: the connection that was used last

## Go straight to

- use: few open connections after a peak (fewest connections): **B** (`varnish-111`). Gain over A 5.5x.
- use: a connection whose data are still in the caches: **B** (`varnish-111`). Gain over A 3.8x.

## Notes

- See the path `idle-connections-that-grow-old` for the way to close the old ones.
- See the path `requests-over-kept-connections` if a new connection is made for each request, or requests wait for each other.
- These numbers are counted in a model. After the load falls A keeps nearly all connections busy enough to stay open, while B lets the surplus grow old. In exchange B opens a few more when the load varies.
- Not exactly the same result: within which of the idle connections is taken.
