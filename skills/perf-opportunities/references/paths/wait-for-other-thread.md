# Wait for other thread

Problem: Two threads take turns; each waits until the other one has finished its part.

Search words: semaphore, handoff, futex, ping-pong, condition variable

## Versions

- **A**: the loop sleeps for 1 ns between two looks
- **B**: the loop gives the processor away with a yield between two looks. Not if no core can be given to a waiting thread.
- **C** `aeron-083`: an empty loop looks at the shared number. Not if no core can be given to a waiting thread.
- **D** `tokio-056` + `aeron-083`: the same loop with a pause instruction. Not if no core can be given to a waiting thread.
- **E**: the thread reads from a pipe, and the other one writes 4 bytes into it
- **F** `duckstation-083` + `dolphin-102`: a number under a lock and a condition variable; the other thread signals it
- **G** `rocksdb-173` + `dolphin-102`: 200 looks with a pause instruction, then as in F; the other thread always signals too

## Go straight to

- threads: 2, a free core for each; rate: the other part takes 0 to 50 us (fewest us added to each round trip): **D** (`tokio-056` + `aeron-083`). Gain over A 9043-13589x, B 2.4-2.9x, C 0.96-1.23x, E 106-152x, F 8.6-410x, G 0.68-179x. Slower than G in "0 ns of work for the other thread, enough cores" (compiled with AVX-512).
  - If no core can be given to a waiting thread: **G** (`rocksdb-173` + `dolphin-102`). Gain over A 52-20002x, E 0.79-224x, F 1.72-20x. Slower than E in "50,000 ns of work for the other thread, enough cores" (compiled with AVX-512).
- threads: 2 beside twice as many busy threads as the processor has; rate: the other part takes up to 1 us (fewest us added to each round trip): **G** (`rocksdb-173` + `dolphin-102`). Gain over A 26484-388037x, B 35994-349705x, C 3.9-5.3x, D 1.87-5.6x, E 5.2-115x, F 1.53-8.3x.
- threads: 2 beside twice as many busy threads as the processor has; rate: the other part takes 50 us (fewest us added to each round trip): **E**. Gain over A 6261-6977x, B 6392-8123x, C 25-26x, D 26-31x, F 4.7-12x, G 4.6-9.2x.

## Notes

- See the path `wait-for-next-item` if one thread waits for items of another one.
- See the path `signal-to-one-waiting-thread` for the kinds of signals on Windows.
- The times are what a round trip takes beyond the work. With free cores and up to 1 us of work: G 0.04 to 0.07 us, C and D 0.06 to 0.08, B 0.2, F 0.5 to 1.3, E 8 to 10; with 50 us of work: C and D 0.1 us, B 0.25, G 4 to 15, F 5 to 34, E 10 to 12. A 0.5 to 0.9 ms with every part.
- Why G is ahead of C and D with short parts is not known. With 50 us of work the times of F and G changed by up to 7 times between the runs.
- Beside busy threads C and D took 1.4 to 5.5 times as long as G with short parts, and A and B 39 to 66 ms.
- Measured on Windows. The time slice and the price of a signal differ between systems.
