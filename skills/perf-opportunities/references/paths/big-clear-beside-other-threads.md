# Big clear beside other threads

Problem: Remove many entries that stand behind one lock while other threads need that lock for short requests.

Search words: eviction, purge, lock hold, mutex

## Versions

- **A**: the whole clear under one lock
- **B** `haproxy-023`: 1,000 entries for each lock. Not if others may never see a table that is cleared in part.
- **C** `haproxy-023`: 30 entries for each lock. Not if others may never see a table that is cleared in part.
- **D**: one entry for each lock. Not if others may never see a table that is cleared in part.
- **E** `haproxy-123`: the lock is kept until one thread waits, from then on one entry for each lock. Not if others may never see a table that is cleared in part.
- **F** `haproxy-123`: the lock is kept until three threads wait, from then on one entry for each lock. Not if others may never see a table that is cleared in part.
- **G**: the lock is given back whenever one thread waits, then taken again and kept until the next one waits. Not if others may never see a table that is cleared in part.
- **H**: the lock is given back whenever three threads wait, then taken again. Not if others may never see a table that is cleared in part.

## Go straight to

- threads: nobody else needs the lock: **A**. Gain over B 1.01-1.05x, C 0.98-1.08x, D 1.14-1.48x, E 1.04-1.08x, F 1.04-1.09x, G 0.94-1.07x, H 1.03-1.07x.
- threads: 3 to 7 others, a request each 5 us or less often; use: the clear shall end soon: **A**. Gain over B 0.81-1.38x, C 0.90-2.1x, D 1.08-2.0x, E 0.96-2.0x, F 1.06-1.99x, G 0.78-2.0x, H 0.90-1.74x. Slower than B in "3 others, a request each 5 us: until it is cleared" (compiled for plain x86-64), C in "3 others, a request each 5 us: until it is cleared" (compiled for plain x86-64), G in "3 others, a request each 100 us: until it is cleared" (compiled for plain x86-64).
- threads: 7 others that ask nearly all the time; use: the clear shall end soon:
  - Compiled for plain x86-64: **A**. Gain over B 1.12x, C 3.9x, D 65x, E 66x, F 67x, G 67x, H 67x.
  - Compiled with AVX-512 allowed: **B** (`haproxy-023`). Gain over A 1.17x, C 3.5x, D 52x, E 53x, F 51x, G 52x, H 50x.
    - If others may never see a table that is cleared in part: **A**.
- threads: 3 to 7 others; use: the others shall wait as short as possible: **G**. Gain over A 33-7440x, B 4.8-52x, C 1.67-3.9x, D 0.80-1.62x, E 0.82-1.32x, F 0.79-1.53x, H 0.97-13x. Slower than D in "7 others, a request each 5 us: wait on average" (compiled for plain x86-64), E in "7 others, a request each 5 us: wait on average" (compiled for plain x86-64), F in "3 others, a request each 5 us: wait on average" (compiled for plain x86-64).
  - If others may never see a table that is cleared in part: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `backlog-under-a-lock` if each item is a piece of work, not only an entry to remove, and the lock shall be given back after a set time or number of items.
- The versions that look for waiting threads need a lock that knows how many wait, such as one that gives out numbers. They also need a fair lock: with an unfair one the clearing thread takes it again before anybody else.
- Short waits have a price: if the others ask nearly all the time, a clear in single entries takes many times longer. 1,000 entries for each lock is the middle way.
