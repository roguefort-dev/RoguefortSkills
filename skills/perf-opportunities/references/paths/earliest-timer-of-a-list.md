# Earliest timer of a list

Problem: In each turn of a loop, tell when the next of many timers fires, while timers are set and removed.

Search words: timer heap, min-heap, deadline, event loop, next deadline

## Versions

- **A**: all timers are compared in each turn
- **B**: the earliest timer is remembered; if it is moved to a later time or removed, all are compared again
- **C** `kafka-007`: a time is kept that is never later than the first timer; all are compared only when this time has come
- **D** `libuv-002`: a binary heap, and each timer knows its place in it
- **E** `haproxy-018`: a tree ordered by time

## Go straight to

- rate: in most turns no timer fires: **C** (`kafka-007`). Gain over A 1.29-9567x, B 0.88-363x, D 0.80-10x, E 1.50-87x. Slower than B in "4 timers, nothing changes, per turn" (compiled with AVX-512), D in "1000 timers, nothing changes, per turn" (compiled with AVX-512).
- rate: a timer fires in every turn; size: up to about 4 timers: **A**. Gain over B 1.05-1.34x, C 1.06-1.11x, D 1.13-1.17x, E 3.5-3.8x.
- rate: a timer fires in every turn; size: 32 timers or more: **D** (`libuv-002`). Gain over A 2.2-167x, B 1.54-93x, C 1.57-93x, E 1.71-2.5x.
- Anything else: **C** (`kafka-007`), the best over all measured cases without special needs. Gain over A 0.90-9567x.

## Notes

- See the path `take-expired-fields` if the due items themselves are taken in each millisecond.
- See the path `due-timer-behind-a-lock` if other threads may enter timers, so that the list has a lock.
- With C the loop must accept a turn without work.
- Not exactly the same result: within the order of timers that fire in the same turn; C may also wake the loop too early, when nothing is due.
