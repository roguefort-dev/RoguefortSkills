# Stack shared by threads

Problem: Threads push numbers of free places onto one shared stack and pop them again.

Search words: treiber, aba, tagged pointer, lock-free, compare-and-swap

## Versions

- **A**: a list under one lock
- **B** `haproxy-127`: a linked list without a lock; its head holds a count that changes with each step, and a thread that loses tries again at once
- **C** `haproxy-127` + `haproxy-124`: the same; a thread that loses waits, and twice as long after each further loss
- **D** `haproxy-127` + `haproxy-124`: a push that loses offers its number in one of 8 side slots for a short time, and a pop that loses looks there

## Go straight to

- threads: 1: **B** (`haproxy-127`). Gain over A 0.97-1.47x, C 0.97-1.03x, D 0.97-1.03x.
- threads: 4 to 8; use: the threads do nothing else: **C** (`haproxy-127` + `haproxy-124`). Gain over A 22-36x, B 9.4-21x, D 2.2-20x.
- threads: 4 to 8; use: about 80 ns of work between two steps: **B** (`haproxy-127`). Gain over A 1.50-2.7x, C 0.71-1.22x, D 0.95-1.16x. Slower than C in "1 pushed then popped, work between, 4 threads" (compiled for plain x86-64).
- Anything else: **C** (`haproxy-127` + `haproxy-124`), the best over all measured cases without special needs. Gain over A 0.98-36x.

## Notes

- See the path `stack-with-separate-pushers-and-poppers` if some threads only push and others only pop.
- See the path `slots-of-a-pool-for-all-threads` if each thread can hold spare places of its own.
- See the path `list-of-idle-workers` if the list holds idle workers and is touched seldom.
- See the path `groups-on-a-shared-stack-of-free-nodes` if whole groups are taken and put back.
- In C one thread often does many steps in a row while the others wait. The sum is fast, a single thread can wait long.
- Without the count in the head a slow thread can take a head that came back for an unchanged one, and the list breaks.
- The places must stay readable for ever: a slow thread may still read the link of a place that is already popped.
- The best change is often to go to the shared stack less: a small list for each thread.
