# Lock asks who holds it

Problem: Take a lock that its owner may take again: compare the owner with the running thread.

Search words: recursive mutex, reentrant, thread id, thread-local

## Versions

- **A**: the number of the thread comes from the system library for each lock
- **B**: the number comes from a real system call for each lock
- **C** `dolphin-185`: the number is kept in a slot of the thread; zero means not asked yet
- **D**: a slot of the thread that is filled by a constructor at the first use
- **E**: the address of a variable of the thread serves as its number
- **F** `envoy-136`: the lock does not store or compare an owner at all. Not if the owner may take the lock a second time.

## Go straight to

- use: taken once and released: **F** (`envoy-136`). Gain over A 1.21-1.24x, B 199x, C 1.21x, D 1.18-1.22x, E 1.21-1.32x.
  - If the owner may take the lock a second time: **A**. Gain over B 161-165x, C 0.98-1.01x, D 0.95-1.01x, E 1.00-1.07x.
- use: taken again several times by its owner: **C** (`dolphin-185`). Gain over A 1.81-1.82x, B 333-338x, D 1.06x, E 1.00-1.06x.
- use: only the question which thread runs: **E**. Gain over A 5.9x, B 1117-1127x, C 1.97x, D 1.97-1.98x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.94-5.9x.

## Notes

- See the path `helpers-that-lock-what-the-caller-holds` if the code can still be changed so that helpers do not lock again.
- The library call is cheap where it only reads memory, as on Windows. Where it enters the kernel, B shows the price.
- Clear a kept number in the child after a fork. An address can be used again by a new thread once the old one has ended.
