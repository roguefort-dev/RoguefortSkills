# State of many connections

Problem: Keep a record for each open connection: every event changes some counters and times, and a timer looks through the times of all connections.

Search words: soa, struct of arrays, cache line, hot cold

## Versions

- **A**: one record holds everything, in the order in which the fields were added, with flags of a byte between wide fields and room for the longest key and digest there is
- **B** `haproxy-050`: the fields are sorted by size, and flags, small numbers, keys and digests have only the width they need
- **C** `haproxy-050` + `varnish-041` + `haproxy-064`: the same, and what only the start phase needs is in a block of its own that is freed after it
- **D** `haproxy-050` + `varnish-041` + `haproxy-064`: the same, but the keys also stand in heap blocks behind pointers
- **E** `haproxy-050` + `varnish-041` + `haproxy-064` + `envoy-049`: the 64 bytes that events and the timer use stand in one array, the rest in a second one. Needs a storage order of its own.

## Go straight to

- size: hundreds of connections; use: events on connections that stay open: **E** (`haproxy-050` + `varnish-041` + `haproxy-064` + `envoy-049`). Gain over A 1.20-1.24x, B 1.13-1.18x, C 1.13-1.17x, D 1.27-1.30x.
  - If the storage order is given: **A**. Gain over B 0.94-0.95x, C 0.93-0.94x, D 1.03-1.08x.
- size: a hundred thousand connections; use: they stay open for many events: **E** (`haproxy-050` + `varnish-041` + `haproxy-064` + `envoy-049`). Gain over A 1.78-3.3x, B 1.78-3.3x, C 1.18-3.1x, D 1.72-2.2x.
  - If the storage order is given: **C** (`haproxy-050` + `varnish-041` + `haproxy-064`). Gain over A 1.04-1.54x, B 1.05-1.56x, D 0.58-1.87x. Slower than D in "100000 connections, a look at all times, for each" (compiled for plain x86-64).
- use: a connection is closed after about ten events: **A**. Gain over B 0.95-0.99x, C 1.69-1.71x, D 3.4x, E 1.78-1.83x.
- use: the memory counts; rate: at most 3 in 100 connections are in the start phase (fewest bytes): **E** (`haproxy-050` + `varnish-041` + `haproxy-064` + `envoy-049`). Gain over A 5.3-5.9x, B 4.3-4.8x, C 1.04-1.05x, D 1.34-1.38x.
  - If the storage order is given: **C** (`haproxy-050` + `varnish-041` + `haproxy-064`). Gain over A 5.1-5.6x, B 4.1-4.6x, D 1.29-1.32x.
- use: the memory counts; rate: all connections are in the start phase (fewest bytes): **B** (`haproxy-050`). Gain over A 1.23x, C 1.03x, D 1.10x, E 1.02x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `small-records-between-long-buffers` if each record is followed by a long buffer of its own.
- The way from D to C is `duckstation-283`: keys of a known largest size stand in the record itself, and each event saves two steps through memory.
- The counters in the 64 bytes of E have 32 bits: they wrap at 4 GB, so add them to wide ones from time to time.
- In E a connection is a number, not an address. A number that is used again needs a mark for its generation.
- Clear the block of the start phase before it is freed: it holds keys.
- A look at the times of 200 connections took about the same time in all versions, 0.15 to 0.30 ns for each.
