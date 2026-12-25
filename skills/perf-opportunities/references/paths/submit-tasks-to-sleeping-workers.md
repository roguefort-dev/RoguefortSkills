# Submit tasks to sleeping workers

Problem: One thread puts tasks into a shared queue, and seven workers wait for them.

Search words: semaphore, condition variable, wakeup, thread pool, spin

## Versions

- **A**: a signal is sent for each task
- **B** `onetbb-042`: a worker announces that it will sleep and looks at the queue once more; a signal is sent only if someone has announced it
- **C** `rayon-064` + `onetbb-042`: the same, and one worker looks for about 20 us before it sleeps; it takes the task without a signal
- **D** `tokio-015`: up to half of the workers look for about 20 us before they sleep; nobody is woken while one looks, and the last one that looks wakes the next when it finds a task
- **E** `tokio-016`: a flag for each worker; only one that sleeps is woken, by its own signal
- **F** `folly-140`: only one worker at a time is being woken; it looks for a short time and wakes the next
- **G** `rayon-064`: every worker looks for about 20 us before it sleeps, and those that look are counted; a task put into an empty queue sends no signal while one looks, any other task sends one if someone sleeps
- **H** `highway-103`: all workers look all the time, and no signal is sent. Not if other work needs the cores while there is no task.

## Go straight to

- size: thousands of tasks of 0.2 us at once: **F** (`folly-140`). Gain over A 1.54-2.2x, B 2.8-4.1x, C 2.0-3.0x, D 1.03-1.20x, E 1.16-1.68x, G 2.6-3.6x, H 2.5-3.8x.
- size: one task of 20 us for each worker at once; use: the time until all are done counts: **H** (`highway-103`). Gain over A 1.31-1.32x, B 1.30-1.31x, C 1.31x, D 2.1x, E 1.31-1.32x, F 2.1x, G 1.30-1.31x.
  - If other work needs the cores while there is no task: **A**. Gain over B 0.99-1.00x, C 1.00x, D 1.57-1.58x, E 1.00x, F 1.59-1.60x, G 1.00x.
- size: one task of 20 us for each worker at once; use: the time of the thread that submits counts: **D** (`tokio-015`). Gain over A 5.5-6.4x, B 5.4-6.4x, C 5.3-6.5x, E 5.3-6.6x, F 0.99-1.14x, G 5.4-6.6x, H 2.5-2.8x.
- rate: a short task every 30 us: **H** (`highway-103`). Gain over A 4.8-24x, B 4.8-23x, C 4.6-22x, D 4.5-23x, E 4.0-18x, F 4.8-23x, G 4.8-23x.
  - If other work needs the cores while there is no task: **E** (`tokio-016`). Gain over A 1.19-1.30x, B 1.21-1.28x, C 1.14-1.29x, D 1.13-1.30x, F 1.20-1.31x, G 1.19-1.27x.
- rate: a short task every 5 us: **D** (`tokio-015`). Gain over A 5.3-27x, B 5.3-27x, C 0.87-1.01x, E 4.4-21x, F 5.4-27x, G 0.94-1.10x, H 1.10-1.35x. Slower than C in "1 task of 1 us, each 5 us: inside submit, per task" (compiled with AVX-512).
- rate: a steady stream, 2 us of work each us: **E** (`tokio-016`). Gain over A 1.00-4.8x, B 1.00-7.0x, C 1.00-4.0x, D 1.00-1.46x, F 1.00-4.9x, G 1.00-6.2x, H 1.00-5.2x.
- Anything else: **D** (`tokio-015`), the best over all measured cases without special needs. Gain over A 0.63-27x. Slower than A in "7 tasks of 20 us at once: until all are done" (compiled with AVX-512).

## Notes

- See the path `short-job-for-a-waiting-team` if one job is cut into shares and the caller waits for all of them.
- See the path `threads-for-short-runs` if a few blocking tasks come now and then and threads can be started or kept.
- See the path `queue-place-of-a-running-task` if the workers are busy and the ring is full.
- See the path `wait-for-next-item` if a single thread waits for the items.
- The announcement needs a full fence between writing "I will sleep" and looking at the queue, and the thread that submits needs one between the task and the look at the announcement. Without them a task can wait for ever.
- C, D and G looked for about 20 us. If the next task comes later, they sleep like the others; looking longer keeps a core busy.
- The work that H, C, D and G take from other programs was not timed. Each thread had a core of its own.
