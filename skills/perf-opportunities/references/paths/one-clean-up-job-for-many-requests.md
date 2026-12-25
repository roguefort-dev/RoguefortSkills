# One clean up job for many requests

Problem: Many requests ask for the same clean-up in the background; it must run again after the last request, but not once for each.

Search words: coalesce, single flight, debounce, pending flag

## Versions

- **A**: each request submits a job; the jobs wait for each other at a lock
- **B** `dolphin-281`: an atomic flag "already submitted"; the job clears it when it starts
- **C** `caffeine-078`: four states: idle, required, running, running with more to do; a request during a run only changes the state
- **D**: each request submits a job, but a job leaves at once if another one is waiting at the lock

## Go straight to

- size: any: **C** (`caffeine-078`). Gain over A 1.29-1044x, B 0.95-8.5x, D 1.07-91x.

## Notes

- With the flag alone (`dolphin-281`) a second job can start during a run and hold a worker at the lock; with the four states (`caffeine-078`) no worker ever waits.
- Not exactly the same result: within the number of runs: after the last request the clean-up has always seen everything.
