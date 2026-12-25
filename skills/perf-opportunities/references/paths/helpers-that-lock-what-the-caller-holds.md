# Helpers that lock what the caller holds

Problem: Run an operation that locks a list and calls helpers which lock the same list again.

Search words: recursive mutex, reentrant, uncontended

## Versions

- **A**: a helper gives back the lock that the thread holds, takes the one it wants, and turns that round at its end
- **B** `postgresql-159`: each thread remembers its innermost lock; if it is the wanted one, nothing is done
- **C** `duckstation-321`: the lock holds the number of its owner and a depth; the owner only counts. Not if helpers also lock other objects, in no fixed order.
- **D** `curl-105`: each helper has a second form without a lock, for callers that hold it. Not if a helper cannot know whether its caller holds the lock. Not if helpers also lock other objects, in no fixed order.

## Go straight to

- threads: one, or several with a list each: **D** (`curl-105`). Gain over A 1.61-3.8x, B 1.40-2.8x, C 1.01-1.57x.
  - If a helper cannot know whether its caller holds the lock: **C** (`duckstation-321`). Gain over A 1.58-2.8x, B 0.95-1.92x.
    - If helpers also lock other objects, in no fixed order: **B** (`postgresql-159`). Gain over A 0.88-2.5x. Slower than A in "4 threads, own lists, 1 helpers (ns of a thread for an operation)" (compiled with AVX-512).
- threads: several on one list: **D** (`curl-105`). Gain over A 2.8-51x, B 0.68-1.81x, C 1.34-6.1x. Slower than B in "4 threads, one list, 4 helpers (ns of a thread for an operation)" (compiled for plain x86-64).
  - If a helper cannot know whether its caller holds the lock: **B** (`postgresql-159`). Gain over A 2.5-28x, C 1.15-3.4x.
- Anything else: **B** (`postgresql-159`), the best over all measured cases without special needs. Gain over A 0.88-28x. Slower than A in "4 threads, own lists, 1 helpers (ns of a thread for an operation)" (compiled with AVX-512).

## Notes

- See the path `lock-asks-who-holds-it` if the lock must know its owner and only the test for the owner is slow.
- C and D keep the outer lock while they take one of another object: two threads that do this in a different order wait for each other for ever. A and B give the outer one back first.
- In B the lock on another object still opens the first one for a moment, so the operation is not whole there.
- In A and B the record of each thread must have lines of the cache for itself. If the records stand side by side in one array, threads slow each other down although they share no list.
- Not exactly the same result: within what other threads see in between: A gives the lock back around each helper, the others hold it for the whole operation.
