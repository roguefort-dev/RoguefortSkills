# Lock of an object with one owner

Problem: Change an object under a lock, although most of the time nobody else holds the object.

Search words: biased locking, mutex, uncontended, compare-and-swap

## Versions

- **A**: a semaphore of the system for each change
- **B**: the lock of the standard library
- **C** `tokio-070`: an atomic counter in front of the semaphore, which is asked only if somebody waits
- **D** `haproxy-105`: with a single reference no lock is taken, else the semaphore. Not if the object can be reached in another way than through its counted references.
- **E** `haproxy-105` + `tokio-070`: with a single reference no lock is taken, else the atomic counter in front of the semaphore. Not if the object can be reached in another way than through its counted references.
- **F** `tigerbeetle-100`: a spinning lock that reads the state before it tries to swap, and gives up its turn after a while

## Go straight to

- threads: one; use: a single reference exists: **D** (`haproxy-105`). Gain over A 596-715x, B 4.3-5.1x, C 4.3-5.1x, E 0.99-1.08x, F 2.1-2.5x.
  - If the object can be reached in another way than through its counted references: **F** (`tigerbeetle-100`). Gain over A 285x, B 2.1x, C 2.0-2.1x.
- threads: one; use: a second reference exists: **F** (`tigerbeetle-100`). Gain over A 284-285x, B 2.0x, C 2.0-2.2x, D 284-285x, E 2.0-2.1x.
- threads: two to four change the same object: **F** (`tigerbeetle-100`). Gain over A 55-235x, B 0.98-2.1x, C 1.02-164x, D 56-228x, E 1.03-165x.
- Anything else: **F** (`tigerbeetle-100`), the best over all measured cases without special needs. Gain over A 55-285x.

## Notes

- Weak references count too: one of them can turn into a second user at any time. The one reference itself must not be shared between threads either.
- A spinning lock wastes time when its holder is stopped by the system. With several threads the lock of the standard library is close to it, and it sleeps in that case.
- The counter in C and E only helps while nobody has to wait. If several threads change the same object all the time, the threads fall asleep in turn, and C and E cost as much as A.
