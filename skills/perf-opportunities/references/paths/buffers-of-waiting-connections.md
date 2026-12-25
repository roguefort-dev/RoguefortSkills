# Buffers of waiting connections

Problem: A server holds thousands of open connections that wait for the next message, and needs a buffer when one arrives.

Search words: idle, keep-alive, buffer pool, websocket, poll

## Versions

- **A**: each connection owns a buffer of the largest size
- **B** `redis-079`: each connection owns a buffer whose size follows its last messages; it shrinks after a pause
- **C** `libuv-069`: a read of zero bytes waits for data; then a buffer is taken from a pool, and given back when it is empty
- **D** `nginx-050` + `kafka-163`: the loop reports data, a buffer is taken from a pool and given back when it is empty
- **E** `curl-068`: all connections read into one buffer of the loop; only a message that is not complete is copied to a buffer of its own. Not if a message is worked on for long, or beside the loop: the one buffer is not free then.

## Go straight to

- use: memory counts; rate: a message for each connection every second or more often (fewest bytes a connection): **E** (`curl-068`). Gain over A 204-2339x, B 204-1171x, C 0.94-32x, D 0.94-32x.
  - If a message is worked on for long, or beside the loop: the one buffer is not free then: **C** (`libuv-069`). Gain over A 32-1795x, B 14-1240x, D 1.00x.
- use: memory counts; rate: a message for each connection every half minute (fewest bytes a connection): **C** (`libuv-069`). Gain over A 1666-54437x, B 77-5427x, D 1.00x, E 0.83-22x. Slower than E in "a message each 30 s, 5% large, 2000 us of work: memory at the peak" (compiled for plain x86-64).
- use: the number of system calls counts (fewest a message): **A**. Gain over B 1.01-1.47x, C 2.0x, D 1.91x, E 1.00x.

## Notes

- This is a counted model of 10,000 connections; nothing was timed.
