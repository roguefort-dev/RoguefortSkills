# One queue for all workers

Problem: One thread hands jobs to several workers; each job is done by one of them.

Search words: spmc, thread pool, work queue, wakeup

## Versions

- **A**: a queue behind a lock, one job at a time
- **B** `haproxy-044`: the same queue, but a worker takes up to 16 jobs with one lock
- **C** `crossbeam-044`: a ring with a turn number in each slot; both sides claim places with compare-and-swap
- **D** `crossbeam-044`: the same ring, but the single producer writes its index without compare-and-swap. Not if several threads hand out jobs.
- **E** `haproxy-129`: a ring for each worker, filled in turn. Not if several threads hand out jobs.
- **F** `haproxy-129`: a ring for each worker, a job goes to the shortest one. Not if several threads hand out jobs.
- **G** `folly-130`: each worker adds one to a shared counter and waits for the item with that number. Not if several threads hand out jobs.

## Go straight to

- threads: 1 worker; use: jobs that take almost no time: **C** (`crossbeam-044`). Gain over A 8.7-9.3x, B 7.7-8.1x, D 0.98-1.00x, E 1.65-1.75x, F 1.09-1.10x, G 3.1-3.2x.
- threads: 3 or more workers; use: jobs that take almost no time: **G** (`folly-130`). Gain over A 13-27x, B 13-25x, C 1.87-2.8x, D 1.84-2.7x, E 1.62-2.8x, F 1.58-2.2x.
  - If several threads hand out jobs: **C** (`crossbeam-044`). Gain over A 6.2-10x, B 6.1-10x.
- use: jobs of about 300 ns or longer: The queue is no longer the limit: all versions are close to each other.
  - Compiled for plain x86-64: **B** (`haproxy-044`). Gain over A 1.13-3.0x, C 0.73-1.50x, D 0.75-1.47x, E 0.76-1.58x, F 0.79-1.37x, G 0.83-1.46x. Slower than C in "1 workers, one job in 16 takes 5 us" (compiled for plain x86-64), D in "1 workers, one job in 16 takes 5 us" (compiled for plain x86-64), E in "1 workers, one job in 16 takes 5 us" (compiled for plain x86-64), F in "1 workers, one job in 16 takes 5 us" (compiled for plain x86-64), G in "1 workers, one job in 16 takes 5 us" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **F** (`haproxy-129`). Gain over A 1.23-1.54x, B 0.93-1.36x, C 0.94-1.39x, D 0.96-1.41x, E 1.02-1.30x, G 0.94-1.41x.
    - If several threads hand out jobs: **B** (`haproxy-044`). Gain over A 1.01-1.63x, C 0.84-1.13x. Slower than C in "1 workers, jobs of 300 ns" (compiled with AVX-512).
- Anything else: **C** (`crossbeam-044`), the best over all measured cases without special needs. Gain over A 0.95-10x.

## Notes

- See the path `one-ring-for-several-senders` if several threads send and one receives.
- See the path `queue-between-two-threads` if one thread sends and one receives.
- See the path `rows-sent-to-several-consumers` if each row belongs to one certain consumer.
- See the path `tasks-that-make-tasks` if the workers make most of the jobs themselves.
- See the path `queue-place-of-a-running-task` if the ring is full because long tasks keep their places.
- With a fixed number for each worker (`folly-130`) a slow job does not hold the others up, but a worker cannot leave without taking its item.
- With a ring for each worker (E, F) jobs wait behind a slow one even if another worker is free.
- Not exactly the same result: within the order in which the workers take the jobs.
