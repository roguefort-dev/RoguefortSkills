# When to flush messages

Problem: Send small messages of 100 bytes to another machine over a stream.

Search words: tcp, nagle, coalesce, buffered write

## Versions

- **A**: one call for each message
- **B** `aeron-028` + `memcached-014`: everything that is queued goes out in one call, up to 64 KB; nothing waits on purpose
- **C** `kafka-033`: the next call is made when the receiver has answered the one before; it takes all that has come meanwhile. Not if the receiver sends no answer that the sender can wait for.
- **D** `pebble-027`: messages are held until the oldest is 20 us old or 16 KB are there. Not if no message may be held back on purpose.
- **E** `nats-033`: the queue is looked at after 2, 4, 8 .. us, and sent as soon as nothing new has come, 16 KB are there or 64 us have passed. Not if no message may be held back on purpose.
- **F** `nginx-018`: messages are held until the oldest is 1 ms old or 16 KB are there. Not if no message may be held back on purpose.

## Go straight to

- rate: 10,000 messages a second; use: age of the middle message on arrival: **A**. Gain over B 0.96-0.99x, C 0.96-0.99x, D 2.9x, E 1.16-1.18x, F 54-55x.
- rate: 100,000 to 1,000,000 messages a second; use: age of the middle message on arrival: **B** (`aeron-028` + `memcached-014`). Gain over A 1.46-15260x, C 1.02-1.13x, D 1.56-2.6x, E 1.58-6.3x, F 7.4-56x.
- rate: 10,000 to 1,000,000 messages a second; use: time that the sender spends in calls: **F** (`nginx-018`). Gain over A 13-132x, B 13-66x, C 13-63x, D 6.3-27x, E 1.35-44x.
  - If no message may be held back on purpose: **B** (`aeron-028` + `memcached-014`). Gain over A 1.00-7.3x, C 0.84-0.99x. Slower than C in "messages of 100 bytes, 1,000,000 a second, time spent sending" (compiled with AVX-512).
- Anything else: **B** (`aeron-028` + `memcached-014`), the best over all measured cases without special needs. Gain over A 1.00-15260x.

## Notes

- See the path `single-loads-of-a-slow-source` if callers wait for answers that one call can bring together.
- See the path `results-reported-over-a-bus` if a device writes small results into memory over a bus.
- See the path `waiting-items-and-a-regular-flush` if a buffer of fixed size is also emptied by a timer.
- The receiver gets the same bytes in the same order; what differs is how late.
- Measured over a connection on one machine, where a call took 7 to 9 us, and with every waiting done in a loop. Over a real network an answer takes longer, so C sends seldomer there. The answer was a number in shared memory: what it costs to send and to read a real one was not measured.
- With 1,000,000 messages a second A falls behind for good: its middle age of 0.19 s only tells how long the run was. B sent 7 messages with a call there.
- Age of the middle message with 10,000, 100,000 and 1,000,000 a second: B 10, 9 and 12 us, D 29, 24 and 20, E 12, 15 and 78, F 560, 510 and 92.
- Age that 1 in 100 messages exceeds: B 15 to 19 us at every rate, D 29 to 36 us.
