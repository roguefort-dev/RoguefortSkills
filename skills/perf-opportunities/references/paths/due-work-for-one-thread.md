# Due work for one thread

Problem: Many threads read a value that is due for renewal every 50 us; exactly one of them renews it, the others go on with the old one.

Search words: single flight, stale-while-revalidate, refresh, try lock

## Versions

- **A**: a thread that finds the work due takes a lock, looks again and claims it
- **B** `varnish-108`: the lock is only tried; a thread that does not get it goes on
- **C** `nginx-073`: a flag beside the time is set with a compare-and-swap, then the time is read again
- **D** `jolt-062`: the lowest bit of the time says "claimed" and is set with one compare-and-swap on the time that was read

## Go straight to

- threads: 1 to 4: **A**. Gain over B 0.95-1.02x, C 0.92-1.02x, D 0.91-1.02x.
- threads: 8 or more: **C** (`nginx-073`). Gain over A 1.06-1.17x, B 1.05-1.11x, D 1.00-1.02x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The time that was read decides nearly always: one read in thousands finds the work due, so the versions are close.
- If the renewal fails, the claim must be taken back, or nobody renews the value again.
- D loses the lowest bit of the time.
