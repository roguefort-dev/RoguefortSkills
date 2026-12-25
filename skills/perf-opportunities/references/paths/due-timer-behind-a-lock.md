# Due timer behind a lock

Problem: In each turn of its loop a thread asks whether the first timer of its list is due; other threads may enter timers too.

Search words: timer heap, event loop, double-checked, deadline

## Versions

- **A**: the lock of the list is taken in each turn
- **B** `haproxy-118`: the number of timers is read without the lock; the lock is taken if there is any
- **C** `haproxy-118` + `kafka-007`: the time of the first timer is kept beside the list, too; the lock is taken only if it has come
- **D** `tokio-108`: the thread has a list of its own without a lock; others put timers into a box with a lock and a count, which the thread reads in each turn. Not if other threads must be able to change or cancel a timer at once.

## Go straight to

- hits: hardly ever a timer in the list: **B** (`haproxy-118`). Gain over A 8.7-12x, C 1.00x, D 1.50-1.67x.
- hits: timers wait; threads: hardly any other thread enters one: **A**. Gain over B 0.99-1.00x, C 1.00-1.05x, D 0.95-1.00x.
- hits: timers wait; threads: another thread enters one all the time; use: the time of a turn counts: **C** (`haproxy-118` + `kafka-007`). Gain over A 1.03-1.31x, B 1.03-1.31x, D 1.01-1.04x.
- threads: another thread enters one all the time; use: how late a timer is taken counts: **D** (`tokio-108`). Gain over A 1.26-1.53x, B 1.26-1.58x, C 1.95-2.1x.
  - If other threads must be able to change or cancel a timer at once: **A**. Gain over B 0.99-1.03x, C 1.31-1.62x.
- Anything else: **B** (`haproxy-118`), the best over all measured cases without special needs. Gain over A 0.97-12x.

## Notes

- See the path `timers-set-by-every-thread` if all threads set and cancel timers all the time.
- See the path `earliest-timer-of-a-list` if only one thread uses the list and the question is how the first timer is found.
- In C and D a look without the lock can miss a timer that is entered at the same moment; the next turn finds it. If the thread goes to sleep between turns, whoever enters an earlier timer must wake it.
- The time beside the list must be written under the lock, whenever the first timer changes, and written and read in one piece (atomic).
- While timers wait, all versions read the clock in each turn, and that hides most of the cost of a lock that is free. If the loop knows the time already, C and D may gain more; this was not measured.
- Not exactly the same result: within the moment at which a timer is taken; none is taken too early.
