# Stack with separate pushers and poppers

Problem: Half of the threads push numbers of places onto one shared stack, the other half pops them.

Search words: treiber, aba, tagged pointer, lock-free, compare-and-swap

## Versions

- **A**: a list under one lock
- **B** `haproxy-127`: a linked list without a lock; its head holds a count that changes with each step, and a thread that loses tries again at once
- **C** `haproxy-127` + `haproxy-124`: the same; a thread that loses waits, and twice as long after each further loss
- **D** `haproxy-127` + `haproxy-124`: a push that loses offers its number in one of 8 side slots for a short time, and a pop that loses looks there
- **E** `haproxy-127` + `haproxy-124`: the same, and the time in the side slot grows with each loss

## Go straight to

- use: the threads do nothing else, or only a little between two steps: **C** (`haproxy-127` + `haproxy-124`). Gain over A 2.7-18x, B 2.0-11x, D 2.5-11x, E 0.89-1.22x. Slower than E in "half push, half pop, no pause, 4 threads" (compiled for plain x86-64).
- threads: 2; use: about 80 ns of work between two steps: **A**. Gain over B 1.04-1.09x, C 1.17-1.23x, D 1.03-1.07x, E 1.21-1.24x.
- threads: 4 to 8; use: about 80 ns of work between two steps: **C** (`haproxy-127` + `haproxy-124`). Gain over A 1.45-3.7x, B 1.05-2.2x, D 1.03-2.6x, E 1.01-1.19x.
- Anything else: **C** (`haproxy-127` + `haproxy-124`), the best over all measured cases without special needs. Gain over A 0.81-18x. Slower than A in "half push, half pop, work between, 2 threads" (compiled for plain x86-64).

## Notes

- See the path `stack-shared-by-threads` if every thread pushes and pops.
- See the path `slots-of-a-pool-for-all-threads` if the same threads take a slot and give it back, and the order of the slots does not matter.
- See the path `groups-on-a-shared-stack-of-free-nodes` if each thread takes and returns whole groups.
- In C one thread often does many steps in a row while the others wait.
- Without the count in the head a slow thread can take a head that came back for an unchanged one, and the list breaks.
- If the order does not matter, a list for each pair of threads avoids the shared head.
