# Choices offered in the first message

Problem: A client sends key shares in its first message without knowing which kind of key exchange the server will choose; a missing share costs one more round trip.

Search words: tls, handshake, hello retry

## Versions

- **A**: a share for every kind
- **B**: no share; the server names the kind first
- **C**: a share for the kind that is the most frequent over all servers
- **D** `boringssl-124`: a share for a kind only if its chance times the price of a miss is above its own price
- **E** `curl-151` + `boringssl-124`: the kind that this server chose last time, otherwise as D. Not if most servers are visited for the first time.
- **F** `nginx-126` + `boringssl-124`: the kept session of this server, otherwise as D. Not if most servers are visited for the first time. Not if sessions are not kept.

## Go straight to

- use: the time added to a visit counts (fewest ms): **E** (`curl-151` + `boringssl-124`). Gain over A 4.4-30x, B 15-377x, C 7.4-330x, D 3.3-11x, F 0.73-2.6x. Slower than F in "two frequent kinds, right chances, round trip 20 ms: time added" (compiled for plain x86-64).
  - If most servers are visited for the first time: **D** (`boringssl-124`). Gain over A 1.00-4.9x, B 2.9-33x, C 2.3-29x.
- use: the bytes sent count (fewest bytes): **E** (`curl-151` + `boringssl-124`). Gain over A 3.3-7.0x, B 1.29-1.69x, C 1.10-2.9x, D 1.62-4.5x, F 0.99-1.90x.
  - If most servers are visited for the first time: **B**. Gain over A 2.6-4.1x, C 0.69-2.2x, D 0.96-3.0x. Slower than C in "one frequent kind, right chances, round trip 20 ms: sent" (compiled for plain x86-64).

## Notes

- Counted with a model of the costs, no time was measured. The gain of D, E and F depends on the prices of a share and of a round trip.
- Not exactly the same result: within the first message: the same kind is agreed on in the end, with more or fewer bytes and round trips.
