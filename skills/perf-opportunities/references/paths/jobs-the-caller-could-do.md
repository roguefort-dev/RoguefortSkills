# Jobs the caller could do

Problem: Do a short job for a caller that waits for the answer, when there is a queue with a few workers.

Search words: inline execution, thread pool, caller runs

## Versions

- **A**: always through the queue: a worker is woken and the caller sleeps until the answer is there
- **B** `nats-110`: the caller does the job itself while one of a few slots is free, else the queue. Not if the job can run only on a thread of the pool.
- **C** `dolphin-014`: the caller always does the job itself. Not if the number of jobs at one time must stay limited, for memory or for a resource. Not if the job can run only on a thread of the pool.

## Go straight to

- size: jobs of about a microsecond; threads: no more callers than workers: **B** (`nats-110`). Gain over A 2.6-10x, C 0.86-1.12x. Slower than C in "short jobs, 4 callers (ns of a caller for a job)" (compiled for plain x86-64).
  - If the job can run only on a thread of the pool: **A**.
- size: jobs of about a microsecond; threads: more callers than workers: **C** (`dolphin-014`). Gain over A 4.6-5.0x, B 1.58x.
  - If the number of jobs at one time must stay limited, for memory or for a resource: **B** (`nats-110`). Gain over A 2.9-3.1x.
    - If the job can run only on a thread of the pool: **A**.
- size: jobs of tens of microseconds; threads: no more callers than workers: **B** (`nats-110`). Gain over A 1.25-1.39x, C 1.00-1.03x.
  - If the job can run only on a thread of the pool: **A**.
- size: jobs of tens of microseconds; threads: more callers than workers: **C** (`dolphin-014`). Gain over A 1.99x, B 1.15-1.16x.
  - If the number of jobs at one time must stay limited, for memory or for a resource: **B** (`nats-110`). Gain over A 1.72-1.74x.
    - If the job can run only on a thread of the pool: **A**.
- use: the number of jobs at one time counts; threads: more callers than workers (fewest jobs): **A**. Gain over B 2.0x, C 2.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- With B, as many jobs as slots and workers together can run at one time. Take the slots out of the same limit if that is too many.
