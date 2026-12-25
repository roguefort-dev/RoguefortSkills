# Timers set by every thread

Problem: Let 8 threads set and cancel timers all the time.

Search words: timer wheel, sharded, per-cpu, mutex

## Versions

- **A**: one timer wheel behind a lock. Needs several free threads.
- **B** `tokio-071`: 8 wheels with a lock each; the number of the timer chooses the wheel. Needs several free threads.
- **C** `tokio-108` + `haproxy-136`: each thread has a wheel of its own that nobody else touches. Not if a timer is often cancelled by another thread than the one that set it. Needs several free threads.

## Go straight to

- rate: the threads do nothing else between two timers: **C** (`tokio-108` + `haproxy-136`). Gain over A 251-254x, B 84-106x.
  - If a timer is often cancelled by another thread than the one that set it: **B** (`tokio-071`). Gain over A 2.4-3.0x.
- rate: about a microsecond of other work between two timers: **C** (`tokio-108` + `haproxy-136`). Gain over A 1.33x, B 1.10-1.11x.
  - If a timer is often cancelled by another thread than the one that set it: **B** (`tokio-071`). Gain over A 1.19-1.21x.

## Notes

- See the path `timers-handed-to-one-thread` if one service thread reports the timers of all.
- See the path `due-timer-behind-a-lock` if one thread owns the list and others rarely enter a timer.
- A timer of another thread is cancelled by a message to its owner, who has to read such messages soon. That was not timed here.
