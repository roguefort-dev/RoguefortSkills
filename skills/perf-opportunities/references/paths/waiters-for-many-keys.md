# Waiters for many keys

Problem: Keep the threads that wait for many locks, and find the next waiter of one certain lock.

Search words: parking lot, futex, hash table, bucket, intrusive

## Versions

- **A**: one linked list of all waiters; a search passes the waiters of other locks
- **B**: one array of all waiters, searched from the start; those behind the one that is taken move up
- **C** `golang-005`: one linked list with one entry for each lock; further waiters of a lock hang on its entry
- **D** `onetbb-025`: 256 lists; the address of the lock chooses one, and a search passes the waiters of other locks in it
- **E** `golang-005` + `onetbb-025`: 256 lists, each with one entry for each lock, on which the further waiters hang
- **F** `golang-005`: a tree with one entry for each lock, on which the further waiters hang
- **G**: a hash table from the lock to a list of its waiters

## Go straight to

- size: 8 waiters: **A**. Gain over B 0.93-0.95x, C 1.84-1.90x, D 0.91-0.95x, E 1.03-1.04x, F 2.3-2.4x, G 1.49-1.63x.
- size: 200 or 2,000 waiters; shape: for 4 to 1,000 locks: **D** (`onetbb-025`). Gain over A 3.0-67x, B 2.7-14x, C 3.1-108x, E 1.06-1.40x, F 2.7-6.6x, G 1.18-2.1x.
- size: 2,000 waiters; shape: all for one lock: **A**. Gain over B 16-17x, C 1.41-1.55x, D 1.20-1.24x, E 1.37-1.43x, F 1.29-1.43x, G 1.63-2.0x.
- size: 20,000 waiters; shape: each for a lock of its own: **G**. Gain over A 415-424x, B 20x, C 695-703x, D 7.7-8.3x, E 8.0-11x, F 2.3x.
- shape: 20 to 2,000 threads wait for a lock that stays held, while 4 busy locks of the same list are given on: **C** (`golang-005`). Gain over A 2.5-592x, B 1.18-40x, D 3.0-593x, E 0.96-1.00x, F 2.6-2.9x, G 1.93-2.1x.
- Anything else: **E** (`golang-005` + `onetbb-025`), the best over all measured cases without special needs. Gain over A 0.70-601x. Slower than A in "2000 waiters, 1 locks" (compiled for plain x86-64).

## Notes

- See the path `wait-for-own-condition` if the threads wait for conditions on one shared state.
- For each lock the waiters come out in the order in which they came.
- Only the bookkeeping was measured, on one thread. The lock around the lists, the sleeping and the waking come on top.
- D and E have a fixed number of lists. With 20,000 locks each list holds about 80 of them: more lists, or a table that grows, are needed there.
- Which case applies is seldom known beforehand: D is the quickest with many locks, but one lock that stays held slowed it down by up to 600 times; E stayed within 2 times of the best up to 2,000 waiters.
