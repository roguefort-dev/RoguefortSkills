# Short critical section lock

Problem: Several threads change a small record, one thread at a time, for a few nanoseconds each.

Search words: spin lock, mutex, backoff, ticket lock, mcs lock

## Versions

- **A** `memcached-093`: the mutex of the standard library, which looks for a moment and then sleeps
- **B**: the critical section of Windows
- **C**: a mutex object of the kernel
- **D** `duckstation-320`: the slim reader/writer lock of Windows, always taken for writing
- **E**: a flag that is swapped again and again until it was free. Not if waiting threads must leave the processor to others, or have different priorities. Not if every thread must get its turn, also when more threads want the lock than the machine has processors.
- **F** `haproxy-130`: a flag that is only read while it is taken, and swapped when it looks free. Not if waiting threads must leave the processor to others, or have different priorities. Not if every thread must get its turn, also when more threads want the lock than the machine has processors.
- **G** `haproxy-130`: the same with pauses that grow, and then the rest of the time slice given away. Not if waiting threads must leave the processor to others, or have different priorities.
- **H**: a ticket lock: each thread draws a number and waits until one common word shows it. Not if waiting threads must leave the processor to others, or have different priorities. Not if more threads may want the lock than the machine has processors.
- **I** `folly-123`: a queue of waiting threads: each looks at a flag in a node of its own, and the one that leaves clears the flag of the next. Not if waiting threads must leave the processor to others, or have different priorities. Not if more threads may want the lock than the machine has processors.

## Go straight to

- threads: 1: **G** (`haproxy-130`). Gain over A 1.57-1.59x, B 2.2-2.5x, C 230-232x, D 1.79-1.97x, E 0.97-1.01x, F 0.98-1.01x, H 0.98-0.99x, I 1.57-1.59x.
  - If waiting threads must leave the processor to others, or have different priorities: **A** (`memcached-093`). Gain over B 1.41-1.60x, C 145-148x, D 1.13-1.25x.
- threads: 4 to 24, not more than the machine runs at once: **A** (`memcached-093`). Gain over B 1.06-3.8x, C 57-700x, D 0.99-1.45x, E 1.00-3.0x, F 0.94-2.9x, G 0.97-2.2x, H 0.97-4.6x, I 0.96-2.9x.
- threads: 96 on 24 logical processors: **A** (`memcached-093`). Gain over B 3.2-3.3x, C 32-34x, D 0.91-0.94x, E 15-18x, F 10-11x, G 1.00-1.03x.
- Anything else: **A** (`memcached-093`), the best over all measured cases without special needs.

## Notes

- See the path `lock-of-an-object-with-one-owner` if nearly always the same thread takes the lock.
- See the path `stored-entry-decoded-under-a-lock` if the lock is held while data is decoded or other work is done that needs no lock.
- H and I give the lock away in the order in which the threads came, so all make about the same number of steps. If the next thread in the line does not run, all behind it wait; therefore they were not measured with 96 threads. With 24 threads their times differed much from run to run.
- With 96 threads some threads of E and F got next to no turns in a whole second in most runs. The slowest thread of D mostly had about half of the mean, that of G a little more than half or better, those of A, B and C at least seven tenths.
- With 24 threads the slowest thread of F did about a third of the mean or less.
- Measured on Windows. The library of another system has another mutex.
