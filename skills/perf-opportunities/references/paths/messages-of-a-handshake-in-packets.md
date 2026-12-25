# Messages of a handshake in packets

Problem: Send the messages of one flight of a conversation in sealed packets (the times here are worked out in a model, not measured).

Search words: quic, datagram, coalesce, tls

## Versions

- **A**: a packet and a call to the system for each message
- **B** `h2o-022`: a packet for each message, all handed over with one call
- **C** `nginx-129`: messages are packed into one packet; a call when it is full and at the end
- **D** `nginx-129` + `h2o-022`: packets are filled, and all of them leave with one call
- **E** `nginx-129` + `h2o-022`: the same, and messages that nobody waits for travel with the next flight. Not if there are no messages that may wait for the next flight.
- **F** `aeron-028`: whole messages are put together as long as they fit; none is split
- **G** `haproxy-157`: each message is sealed alone and given over with a call that says more will follow, so that the transport fills its packets
- **H** `h2o-022`: the first message leaves at once, the others together

## Go straight to

- shape: several small messages; use: the time until the last needed byte counts (fewest us of the model): **C** (`nginx-129`). Gain over A 1.60-5.1x, B 1.81-5.1x, D 1.00-1.02x, E 0.97-1.00x, F 1.03-1.20x, G 1.02-1.11x, H 1.18-1.37x.
- shape: several small messages; use: the time until the first packet counts (fewest us of the model): **A**. Gain over B 1.31-45x, C 2.9-8.0x, D 3.9-46x, E 3.9-45x, F 1.30-3.5x, G 3.9-8.1x, H 1.00x. Sending the first message at once and the others together is as quick here, and the last byte leaves much earlier.
- shape: one message larger than a packet; use: the time until the last needed byte counts (fewest us of the model): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x, G 1.00x, H 1.00x.
- shape: several small messages; use: the work of the processor counts: **F** (`aeron-028`). Gain over A 1.03-1.49x, B 1.01-1.17x, C 1.00-1.01x, D 0.96-0.99x, E 0.96-0.99x, G 1.03-1.49x, H 1.00-1.01x.
- shape: one message larger than a packet; use: the work of the processor counts: **A**. Gain over B 1.00x, C 2.2x, D 1.00x, E 1.00x, F 1.02x, G 1.00x, H 1.00x.
- Anything else: **H** (`h2o-022`), the best over all measured cases without special needs. Gain over A 1.00-1.48x.

## Notes

- See the path `messages-of-several-threads-on-one-connection` if the messages come from several threads at any time.
- The model has fixed costs for a packet, a call, a byte and a lost packet; measure on your own line.
- The end of a flight must always send what is left in the packet, or both sides wait for each other.
- Not exactly the same result: within how the messages share packets, and when each packet leaves.
