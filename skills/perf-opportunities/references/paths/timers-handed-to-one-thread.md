# Timers handed to one thread

Problem: Several threads set timers, and a service thread reports those that are due.

Search words: timer heap, sharding, spsc ring, mpsc queue, per-thread

## Versions

- **A**: the threads send their timers through one shared ring to the service thread, which keeps the heap
- **B** `seastar-110`: each thread has a ring of its own to the service thread, which keeps the heap. Not if timers may not come hundreds of microseconds late or more while several threads set many without a pause.
- **C** `tokio-071`: each thread has a heap with a lock of its own and enters its timers itself; the service thread looks at the first time of each heap and takes the lock only if it has come. Not if timers may not come hundreds of microseconds late or more while several threads set many without a pause.
- **D**: one heap for all behind a lock; every thread enters its timers itself

## Go straight to

- threads: one that sets timers; use: time of this thread for a timer: **A**. Gain over B 0.80-1.01x, C 1.05-3.8x, D 1.05-3.8x. Slower than B in "1 threads, one at a time, due after 5 to 10 ms: setting one" (compiled for plain x86-64).
- threads: three or more that set timers; rate: many timers without a pause; use: time of these threads for a timer: **C** (`tokio-071`). Gain over A 3.6-16x, B 0.81-16x, D 7.2-57x. Slower than B in "3 threads, one at a time, due after 5 to 10 ms: setting one" (compiled for plain x86-64).
  - If timers may not come hundreds of microseconds late or more while several threads set many without a pause: **A**. Gain over D 1.78-5.6x.
- threads: three or more that set timers; rate: about 200 ns of other work between two calls; use: time of these threads for a timer: **A**. Gain over B 0.90-0.99x, C 0.95-1.25x, D 1.13-4.7x.
- use: time until all timers are set and reported: **A**. Gain over B 0.91-1.14x, C 1.05-3.2x, D 1.06-5.3x.
- rate: many timers without a pause, due within 0.1 ms; use: how late a timer is reported (fewest us): **D**. Gain over A 6.0-190x, B 7.9-579x, C 0.82-4303x. Slower than C in "1 threads, 16 in one call: late" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `timers-set-by-every-thread` if each thread can also watch its own timers, or most timers are cancelled.
- See the path `commands-of-several-threads-under-a-deadline` if the receiving thread must never wait.
- C saves time for the callers by making timers late. If several threads set timers without a pause, C reports those that are due soon far later than A, by milliseconds; B lies between them. If timers must be on time under such a load, C is the wrong choice.
- With other work between two timers and up to three threads, every version reported a timer within a microsecond. With timers due after 5 to 10 ms and five threads without a pause, A and B were later than C.
- C wins time for the callers only while they set timers faster than a service thread can take them in. The heaps then hold the backlog instead of a full ring that makes the callers wait.
- A timer that is cancelled was not measured. In C its owner can take it out itself.
- Not exactly the same result: within how late a timer is reported.
