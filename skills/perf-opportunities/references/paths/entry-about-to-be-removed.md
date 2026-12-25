# Entry about to be removed

Problem: A thread meets an entry that another thread is about to remove and has to wait until it is gone.

Search words: mark bit, spin, backoff, latch

## Versions

- **A**: the thread turns in a loop until the entry is gone
- **B**: the thread takes the lock at once that the remover holds
- **C** `rocksdb-173`: a loop with a limited number of pauses, then the lock
- **D** `rocksdb-173`: a short loop with pauses, then a flag and a sleep; the remover wakes the sleepers
- **E** `nginx-106`: the number of pauses doubles up to a limit, then the thread gives way to others

## Go straight to

- rate: gone after a fraction of a microsecond; threads: 1 waits: **A**. Gain over B 1.13-1.15x, C 1.00-1.03x, D 0.98-1.02x, E 3.2-3.4x.
- rate: gone after a fraction of a microsecond; threads: 4 wait: **A**. Gain over B 1.84-2.0x, C 0.97-1.01x, D 0.97-1.02x, E 1.76x.
- rate: gone after 20 microseconds or more: **A**. Gain over B 81-250x, C 80-206x, D 73-113x, E 1.78-2.6x.
- use: processor time spent on waiting: **B**.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.00-0.88x. Slower than A in "gone after 1000 us, 4 waiting: delay" (compiled with AVX-512).

## Notes

- Turning keeps a processor busy all the time.
- With more threads than processors a thread that only turns (A) can keep the remover itself from running.
