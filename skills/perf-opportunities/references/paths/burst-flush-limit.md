# Burst flush limit

Problem: Messages come in bursts to a queue; decide after how many of them they are sent in one write.

Search words: coalesce, writev, nagle

## Versions

- **A**: a write for each message
- **B** `h2o-022`: a write only when no more message waits
- **C**: a write after 8 messages, or when none waits
- **D**: a write after 64 messages, or when none waits
- **E**: a write after 1,024 messages, or when none waits
- **F** `capnp-068`: a write after 8 messages, then after 16, 32 and so on up to 1,024, or when none waits

## Go straight to

- size: bursts of up to 10 messages (fewest units of simulated time): **B** (`h2o-022`). Gain over A 1.00-8.2x, C 1.00-1.79x, D 1.00x, E 1.00x, F 1.00-1.79x.
- size: bursts of 100 to 1,000 messages; rate: a write costs about as much as 5 messages (fewest units of simulated time): **D**. Gain over A 3.4-5.2x, B 1.17-1.75x, C 0.99-1.43x, E 1.17-1.75x, F 0.94-1.34x.
- size: bursts of 100 to 1,000 messages; rate: a write costs as much as 50 messages or more (fewest units of simulated time): **B** (`h2o-022`). Gain over A 17-193x, C 2.7-24x, D 0.91-3.5x, E 1.00x, F 0.90-2.8x.
- size: bursts of 100,000 messages (fewest units of simulated time): **E**. Gain over A 5.9-334x, B 1.34-1.97x, C 1.60-42x, D 1.06-5.9x, F 1.00-1.02x.

## Notes

- See the path `small-requests-over-tcp` if each message is a request, and the sender waits for its answer.
- See the path `waiting-items-and-a-regular-flush` if a rest must go after some time.
- This is a simulation: a message costs one unit on each side, and the receiver works while the sender goes on.
- Without a limit the queue grows with the burst: watch its memory.
