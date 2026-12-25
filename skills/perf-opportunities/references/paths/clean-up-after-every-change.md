# Clean up after every change

Problem: Threads put changes on a list, and somebody has to apply them under a lock.

Search words: try lock, combining, pending list, contention

## Versions

- **A**: every thread waits for the lock, then applies what is on the list
- **B** `haproxy-122`: a thread tries the lock; if it is taken, it goes on; the holder looks at the list again after the unlock. Not if the change must be applied when the call returns.
- **C** `kafka-111`: the same with a flag "something changed", set before the try and looked at after the unlock. Not if the change must be applied when the call returns.
- **D** `haproxy-120`: the thread that put its change on an empty list waits for the lock and applies all; the others go on. Not if the change must be applied when the call returns.

## Go straight to

- threads: one: **A**. Gain over B 0.93-1.01x, C 1.00-1.52x, D 0.94-1.01x.
- threads: 4 to 8; rate: changes without a pause: **D** (`haproxy-120`). Gain over A 2.0-6.7x, B 1.32-3.8x, C 1.42-8.2x.
  - If the change must be applied when the call returns: **A**.
- threads: 4 to 8; rate: other work between two changes: **D** (`haproxy-120`). Gain over A 1.00-5.7x, B 0.83-2.2x, C 0.80-1.80x. Slower than B in "cheap records, work between, 4 threads" (compiled for plain x86-64), C in "cheap records, work between, 4 threads" (compiled for plain x86-64).
  - If the change must be applied when the call returns: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In B and C the holder must look again after it has given the lock back, or a change that came just before stays on the list.
- One unlucky thread can apply the changes of all others for a long time.
- Not exactly the same result: within the moment a change is applied: A returns after it was, the others may leave it to another thread.
