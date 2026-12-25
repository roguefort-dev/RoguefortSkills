# Messages of several threads on one connection

Problem: Several threads send messages on one connection (the times here are worked out in a model, not measured).

Search words: combining, writev, corking, mutex

## Versions

- **A**: each thread takes the lock of the connection and writes its message with a call of its own
- **B** `nats-170`: threads append to a queue; one writer thread takes what is there and writes it with one call
- **C** `h2o-022`: threads append to a queue; the loop writes once in each turn, and at once if nothing else is to do
- **D** `kafka-033` + `nats-117`: threads append to a queue; the first one writes for all until the queue is empty

## Go straight to

- threads: two; use: the delay of a message counts: **A**. Gain over B 1.02-2.9x, C 2.8-9.8x, D 0.95-1.01x.
- threads: eight; use: the delay of a message counts: **D** (`kafka-033` + `nats-117`). Gain over A 1.00-4.5x, B 1.01-414x, C 2.2-9.4x.
- threads: any; use: the time a sender is held up counts: **B** (`nats-170`). Gain over A 51-1589x, C 1.00x, D 4.0-199x.
- threads: any; use: the time until all is sent counts: **C** (`h2o-022`). Gain over A 1.00-77x, B 1.00-2.5x, D 1.00-1.97x.
- threads: any; use: the number of calls to the system counts (fewest a message): **C** (`h2o-022`). Gain over A 1.02-377x, B 1.00-18x, D 1.02-37x.
- Anything else: **B** (`nats-170`), the best over all measured cases without special needs. Gain over A 0.01-1589x. Slower than A in "8 threads, 2 us between messages, a write 20 us: delay" (compiled for plain x86-64).

## Notes

- See the path `messages-of-a-handshake-in-packets` if one thread knows all messages of a flight.
- The model has fixed costs for a call, a byte and for waking the writer; measure on your own connection.
- The queue needs a limit and a rule for the case that it is full, or a slow receiver fills the memory.
- In the version in which the first one writes for all, one unlucky thread can write for the others for a long time.
- Not exactly the same result: within when a message is written and who learns of an error: with a queue the sender goes on before its message was written.
