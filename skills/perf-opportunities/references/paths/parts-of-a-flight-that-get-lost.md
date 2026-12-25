# Parts of a flight that get lost

Problem: Send a group of packets and repeat what gets lost until the answer comes.

Search words: retransmit, dtls, timeout, handshake, udp

## Versions

- **A**: no confirmations; after a fixed time everything is sent again
- **B**: a confirmation for each packet, but everything is sent again
- **C** `boringssl-121`: a confirmation for each packet, and only what is not confirmed is sent again
- **D** `boringssl-121` + `haproxy-162`: the same, with one confirmation for all after a quarter of the waiting time
- **E** `boringssl-121` + `haproxy-162`: the same, with a confirmation for every second packet
- **F** `boringssl-121` + `aeron-138`: a confirmation at once only if there is a gap, and then the missing part is sent at once
- **G** `tigerbeetle-111`: the waiting time follows the measured round trip; everything is sent again. Not if the time of a round trip is not known yet.
- **H** `boringssl-121` + `haproxy-162` + `tigerbeetle-111`: measured waiting time, one late confirmation, only missing parts. Not if the time of a round trip is not known yet.
- **I** `boringssl-121` + `aeron-138` + `tigerbeetle-111`: measured waiting time, a confirmation at once for a gap, only missing parts. Not if the time of a round trip is not known yet.

## Go straight to

- rate: some packets get lost; use: the time until the answer counts (fewest ms of): **I** (`boringssl-121` + `aeron-138` + `tigerbeetle-111`). Gain over A 1.03-7.7x, B 1.03-7.7x, C 1.03-14x, D 1.03-8.0x, E 1.03-14x, F 1.01-3.9x, G 0.95-1.96x, H 1.00-2.1x.
  - If the time of a round trip is not known yet: **F** (`boringssl-121` + `aeron-138`). Gain over A 0.99-2.3x, B 0.99-2.3x, C 1.00-4.2x, D 1.00-2.9x, E 1.00-4.2x.
- rate: some packets get lost; use: the bytes sent count (fewest bytes): **C** (`boringssl-121`). Gain over A 1.02-2.1x, B 1.02-2.1x, D 1.00-1.20x, E 1.00-1.20x, F 1.00-1.20x, G 1.02-2.9x, H 1.00-1.21x, I 1.00-1.21x.
- rate: no packet gets lost (fewest ms of): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x, G 1.00x, H 1.00x, I 1.00x.

## Notes

- Counted in a model with an assumed delay and random losses, not timed on a network.
- Not exactly the same result: within which packets are sent and when; the receiver gets the whole group in every case.
