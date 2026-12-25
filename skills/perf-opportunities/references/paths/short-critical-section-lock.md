# Short critical section lock

Problem: Several threads change a small record, one thread at a time, for a few nanoseconds each.

Search words: spin lock, mutex, backoff, critical section

## Versions

- **A** `memcached-093`: the mutex of the standard library, which looks for a moment and then sleeps
- **B**: the critical section of Windows
- **C**: a mutex object of the kernel
- **D** `duckstation-320`: the slim reader/writer lock of Windows, always taken for writing
- **E**: a flag that is swapped again and again until it was free. Not if waiting threads must leave the processor to others, or have different priorities. Not if every thread must get its turn, also when more threads want the lock than the machine has processors.
- **F** `haproxy-130`: a flag that is only read while it is taken, and swapped when it looks free. Not if waiting threads must leave the processor to others, or have different priorities. Not if every thread must get its turn, also when more threads want the lock than the machine has processors.
- **G** `haproxy-130`: the same with pauses that grow, and then the rest of the time slice given away. Not if waiting threads must leave the processor to others, or have different priorities.

## Go straight to

- threads: 1: **G** (`haproxy-130`). Gain over A 1.57-1.66x, B 2.2-2.3x, C 224-237x, D 1.76-1.78x, E 0.98-1.03x, F 0.98-1.01x.
  - If waiting threads must leave the processor to others, or have different priorities: **A** (`memcached-093`). Gain over B 1.37-1.43x, C 143x, D 1.07-1.13x.
- threads: 4 to 24, not more than the machine runs at once: **A** (`memcached-093`). Gain over B 1.05-3.8x, C 42-258x, D 1.00-1.35x, E 0.89-3.0x, F 1.00-2.9x, G 0.99-2.1x. Slower than E in "4 threads, 100 loops of other work between two steps" (compiled with AVX-512).
- threads: 96 on 24 logical processors: **D** (`duckstation-320`). Gain over A 1.20-1.21x, B 3.9x, C 25x, E 15-20x, F 9.9-11x, G 1.27-1.29x.
- Anything else: **A** (`memcached-093`), the best over all measured cases without special needs.

## Notes

- See the path `lock-of-an-object-with-one-owner` if nearly always the same thread takes the lock.
- See the path `stored-entry-decoded-under-a-lock` if the lock is held while data is decoded or other work is done that needs no lock.
- With 96 threads some threads of E and F got next to no turns in a whole second. The slowest thread of D had about half of the mean, those of A, B, C and G at least two thirds.
- With 24 threads the slowest thread of F did a quarter to a third of the mean, that of G often less than half.
- Measured on Windows. The library of another system has another mutex.
