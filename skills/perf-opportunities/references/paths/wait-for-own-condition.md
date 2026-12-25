# Wait for own condition

Problem: Threads wait until a shared state fulfils a condition of their own; another thread changes the state.

Search words: condition variable, thundering herd, notify, targeted

## Versions

- **A**: one condition variable; each change wakes all waiters, and each tests its condition again
- **B** `capnp-052`: waiters leave their condition as a function; the thread that gives the lock back tests them and hands the lock to the first one that can go on. Not if the conditions are long, can fail, or read more than the guarded state.
- **C** `rocksdb-174`: a condition variable for each condition; the changing thread wakes only that one. Not if the changing thread cannot tell whose condition has come true.

## Go straight to

- threads: 1 to 7 waiters; rate: a change seldom makes a condition true: **B** (`capnp-052`). Gain over A 23-208x.
  - If the conditions are long, can fail, or read more than the guarded state: **A**.
- threads: nobody waits: **A**. Gain over B 1.02-1.30x, C 1.00x.
- threads: 2 to 8 pass a turn round, with no other work between: **A**. Gain over B 1.00-18x, C 0.99-13x.
- threads: 2 to 8 pass a turn round; use: as few wake-ups as possible (fewest wake-ups): **C** (`rocksdb-174`). Gain over A 1.00-4.0x.
  - If the changing thread cannot tell whose condition has come true: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `signal-to-one-waiting-thread` if only one thread waits, for one signal.
- See the path `waiters-for-many-keys` if the threads wait for locks, each for a certain one.
- With rare conditions only the time that the changing thread spends in a change was counted, not how soon a waiter goes on; C was not measured there.
- In the round of 8 threads the time of A differed by more than half from run to run, and all three came out alike; with 4 threads A was far ahead in every run.
- B tests the conditions of all waiters at each change, while it holds the lock.
