# Count kept by one thread

Problem: Count events that only one thread counts.

Search words: relaxed, plain store

## Versions

- **A** `envoy-113`: a plain addition. Not if a second thread reads or writes the counter.
- **B**: an atomic addition
- **C**: an atomic load, a plain addition and an atomic store

## Go straight to

- size: any: **C**. Gain over A 1.00x, B 3.0-3.1x.

## Notes

- See the path `state-used-by-one-thread` if the state is more than one number.
- See the path `handle-passed-to-a-call` if the number counts the users of an object.
- See the path `one-counter-with-one-writer` if there are hundreds of counters, or other work of tens of nanoseconds lies between two events.
- C needs no more time than A, and other threads may read the counter. With two threads that write, C loses counts and only B is right.
- For many writers give each thread a counter of its own, updated as in C, and add them up when somebody asks.
