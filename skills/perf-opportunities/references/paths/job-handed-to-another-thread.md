# Job handed to another thread

Problem: A thread that has work of its own, such as the loop for the frames of a game, meets jobs that another thread could do.

Search words: work stealing, main thread, condition variable

## Versions

- **A**: the thread does each job itself
- **B**: a new thread is started for each job. Needs several free threads.
- **C** `duckstation-189` + `dolphin-133`: the job is put into a queue, and one of 4 threads that wait there does it. Needs several free threads.
- **D**: a waiting thread does the job, and the caller waits after each one until it is done. Needs several free threads.
- **E** `mgba-164`: a waiting thread does the jobs; the caller goes on with its own work and waits once, before it reads the results. Needs several free threads.

## Go straight to

- use: the result is not needed at once, and only the time of the calling thread counts: **C** (`duckstation-189` + `dolphin-133`). Gain over A 10-11x, B 4.9-5.0x.
  - On one thread: **A**.
- use: all results are needed at the end of the step, and the caller has as much work of its own; size: jobs of 0.5 to 20 microseconds: **E** (`mgba-164`). Gain over A 1.88-2.0x, D 2.0-2.1x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `pieces-of-work-on-several-threads` if nobody has anything else to do and all pieces are to be done as early as possible.
- See the path `hand-items-to-other-thread` if the question is how the items reach the other thread.
- In the first case the jobs still take the same time; they only move to other threads. If the queue fills faster than the threads empty it, limit its length.
- Copy what the job needs if the caller goes on and changes it.
- If the caller has no work of its own, waiting once gains only the overlap of the hand-overs.
