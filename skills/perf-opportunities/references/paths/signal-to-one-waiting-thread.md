# Signal to one waiting thread

Problem: On Windows, one thread gives a signal to a waiting thread, which gives one back.

Search words: event, semaphore, waitonaddress, srwlock, handoff

## Versions

- **A**: a lock and a condition variable of the library (here that of Rust)
- **B** `dolphin-184`: an event object of the system
- **C** `dolphin-184`: the thread waits on the address of a number that the other one changes

## Go straight to

- size: any: **A**. Gain over B 13-17x, C 1.11-1.27x.

## Notes

- See the path `signal-for-a-waiting-reader` if messages go through a ring and the reader sleeps only when it is empty.
- See the path `wait-for-other-thread` if the thread may also look in a loop before it sleeps.
- See the path `wait-for-own-condition` if several threads wait, each for a condition of its own.
- A and C take the same time within the difference between two runs, and which one is ahead changes: there is no reason to replace this condition variable. Other libraries have other condition variables, which were not timed.
