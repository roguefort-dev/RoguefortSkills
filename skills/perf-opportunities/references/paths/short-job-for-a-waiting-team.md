# Short job for a waiting team

Problem: A program cuts a job of some microseconds into one share for each thread of a team, starts them and waits until all are done.

Search words: fork-join, spin, barrier, thread pool, wakeup

## Versions

- **A**: the caller wakes one sleeping worker for each share and sleeps until the last share is done
- **B** `ffmpeg-211`: the caller does one share itself and wakes workers for the others
- **C** `ffmpeg-211`: the shares are taken from a counter, and the caller takes shares too until none is left
- **D** `tokio-018` + `tokio-016`: caller and workers look for some time before they sleep, and a wake-up is sent only to those who sleep
- **E** `tokio-018` + `tokio-016` + `ffmpeg-211`: the same, and the caller does one share itself
- **F** `highway-103`: workers never sleep: they look for the next job all the time. Not if other work needs the cores while there is no job.

## Go straight to

- rate: the next job comes within 20 us: **D** (`tokio-018` + `tokio-016`). Gain over A 1.36-13x, B 1.04-11x, C 1.04-11x, E 0.90-1.01x, F 0.80-1.02x. Slower than E in "8 shares of 1 us, pause 0 us" (compiled for plain x86-64), F in "4 shares of 20 us, pause 0 us" (compiled with AVX-512).
- rate: the next job comes after 300 us: **F** (`highway-103`). Gain over A 1.38-13x, B 1.32-12x, C 1.04-12x, D 1.21-9.2x, E 1.17-8.1x.
  - If other work needs the cores while there is no job: **C** (`ffmpeg-211`). Gain over A 1.08-2.2x, B 1.00-1.77x, D 0.78-1.37x, E 0.69-1.14x. Slower than D in "8 shares of 1 us, pause 300 us" (compiled with AVX-512), E in "8 shares of 1 us, pause 300 us" (compiled with AVX-512).
- Anything else: **D** (`tokio-018` + `tokio-016`), the best over all measured cases without special needs. Gain over A 1.12-13x.

## Notes

- See the path `launch-a-group-and-wait` for many small tasks instead of one share for each thread.
- See the path `submit-tasks-to-sleeping-workers` if single tasks go into a queue and nobody waits for them together.
- See the path `threads-for-a-small-job` if the question is whether a job is worth more than one thread.
- See the path `group-of-threads-told-to-stop` if each thread gets an order of its own that it must carry out, such as to stop.
- See the path `task-graph-run-for-every-block` if the shares depend on each other.
- D and E looked for about 50 us before they slept, so after the longer pause they had to be woken. Looking longer than the usual pause makes them as fast as F, but keeps the cores busy.
- D, E and F need a core for each thread. With more threads than cores a looking thread can hold up the one that has work.
