# Commands of several threads under a deadline

Problem: Several threads send messages to one thread that has a deadline and must not wait.

Search words: mpsc, wait-free, lock-free, real-time

## Versions

- **A**: a queue with one lock for both sides
- **B** `crossbeam-044`: a ring with a turn number in each place; places are claimed with compare-and-swap
- **C** `jemalloc-112`: a linked stack of nodes; the receiver takes it as a whole and turns it round
- **D** `seastar-110`: a ring for each sender, without any lock
- **E** `supercollider-082`: one simple ring; the senders share a lock that the receiver never takes

## Go straight to

- use: the time of the receiver counts; threads: 1 sender: **E** (`supercollider-082`). Gain over A 1.09-1.75x, B 0.77-4.2x, C 1.72-9.1x, D 0.90-1.25x. Slower than B in "calm, 1 senders, receiver, mean" (compiled for plain x86-64), D in "busy, 1 senders, receiver, slowest of 100" (compiled for plain x86-64).
- use: the time of the receiver counts; threads: 3 or more senders: **E** (`supercollider-082`). Gain over A 0.56-7.6x, B 1.42-5.3x, C 2.0-16x, D 0.50-1.94x. Slower than A in "calm, 3 senders, receiver, slowest of 100" (compiled for plain x86-64), D in "calm, 3 senders, receiver, slowest of 100" (compiled for plain x86-64).
- use: the time of a sender counts: **D** (`seastar-110`). Gain over A 1.03-20x, B 0.35-7.4x, C 2.3-9.3x, E 0.99-28x. Slower than B in "calm, 1 senders, sender, for each message" (compiled with AVX-512).
- Anything else: **D** (`seastar-110`), the best over all measured cases without special needs. Gain over A 1.01-20x.

## Notes

- See the path `timers-handed-to-one-thread` if the messages are timers.
- The rings (B, D, E) have a fixed size: a sender must wait or drop the message when one is full. The stack (C) needs memory for each message.
