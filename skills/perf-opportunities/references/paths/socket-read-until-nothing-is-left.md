# Socket read until nothing is left

Problem: Read a whole message from a connection that does not block.

Search words: edge triggered, eagain, epoll, recv, event loop

## Versions

- **A**: wait for the event, then read until the system says that nothing is left
- **B** `haproxy-145`: wait for the event, then read until a read brings less than the buffer holds. Not if the system reports new data only once (edge-triggered), or if TLS or another layer cuts the reads short.
- **C** `haproxy-143` + `haproxy-145`: read before waiting; wait only if nothing was there; stop after a short read. Not if the system reports new data only once (edge-triggered), or if TLS or another layer cuts the reads short.
- **D** `nginx-117`: wait for the event, ask how many bytes are waiting, read until they have come

## Go straight to

- use: time; rate: the data are nearly always there already: **C** (`haproxy-143` + `haproxy-145`). Gain over A 1.12-1.24x, B 1.10-1.17x, D 1.12-1.24x.
  - If the system reports new data only once (edge-triggered), or if TLS or another layer cuts the reads short: **A**. Gain over D 1.00-1.01x.
- use: time; rate: the data nearly always come after the server has looked: **A**. Gain over B 0.95-1.00x, C 1.00-1.04x, D 1.00x.
- use: calls of the system; rate: the data are nearly always there already (fewest calls per message): **C** (`haproxy-143` + `haproxy-145`). Gain over A 1.50-3.0x, B 1.33-2.0x, D 1.50-3.0x.
  - If the system reports new data only once (edge-triggered), or if TLS or another layer cuts the reads short: **A**. Gain over D 1.00x.
- use: calls of the system; rate: the data nearly always come after the server has looked (fewest calls per message): **B** (`haproxy-145`). Gain over A 1.00-1.50x, C 1.25-1.50x, D 1.00-1.50x.
  - If the system reports new data only once (edge-triggered), or if TLS or another layer cuts the reads short: **A**. Gain over D 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The times contain the write of the client on the same machine, so the gains in your server are larger than shown.
- A message exactly as large as the buffer costs B the failing read again.
- In D the question was a call of its own. Where the event brings the number of bytes with it, that call falls away; this was not measured.
- A closed connection gives a read of zero bytes; all versions must treat it as the end.
