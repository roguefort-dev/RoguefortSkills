# List of idle workers

Problem: Keep a list of idle workers; a worker puts itself on it, and whoever has work takes one from it.

Search words: lifo, wakeup, treiber, thread pool

## Versions

- **A** `tokio-081`: a list behind a plain lock
- **B**: a stack without a lock: an atomic exchange of the head, with a counter against reuse

## Go straight to

- threads: 1: **A** (`tokio-081`). Gain over B 0.86-1.00x. Slower than B in "list of idle workers, 1 threads, nothing else to do" (compiled for plain x86-64).
- threads: 8; rate: at most about a microsecond of other work between two accesses: **B**. Gain over A 1.39-2.8x.
- threads: 8; rate: about 20 microseconds of other work between two accesses: **A** (`tokio-081`). Gain over B 1.00x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-2.8x.

## Notes

- See the path `stack-shared-by-threads` if the list stays hot and the question is which stack without a lock.
- The stack is hard to get right: without the counter a worker that was taken and put back in the meantime breaks the list.
- The best change is to go to the list less often; then the plain lock is enough.
