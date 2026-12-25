# Pool for a short command

Problem: A command hands its jobs to a pool of threads, but often has no job or only a few short ones.

Search words: thread pool, startup, spawn

## Versions

- **A**: 8 threads are started when the command starts
- **B** `libuv-064` + `duckstation-260`: 8 threads are started just before the first job
- **C**: the pool starts empty; a job starts one more thread if none is idle, up to 8
- **D** `nats-104`: a small pool of its own with 2 threads, started at the first job
- **E** `nats-104`: the same with 4 threads
- **F** `nats-104`: up to 8 threads, but only 2 jobs run at a time
- **G** `jemalloc-017`: the caller does the first two jobs itself; 4 threads are started at the third
- **H** `nats-108`: up to 4 threads, one more if none is idle; when all jobs are handed over, the caller works too
- **I**: the caller does all jobs itself

## Go straight to

- size: no job or a single one: **I**. Gain over A 1.11-162150x, B 1.10-99x, C 1.07-22x, D 1.05-33x, E 1.08-55x, F 1.05-20x, G 1.01-1.55x, H 1.05-23x.
- size: about 4 jobs; use: a job takes a few microseconds: **I**. Gain over A 20-23x, B 21-24x, C 12-13x, D 7.6-8.2x, E 12-14x, F 11-12x, G 12-14x, H 12-14x.
- size: about 4 jobs; use: a job takes 40 microseconds to a millisecond: **H** (`nats-108`). Gain over A 1.08-1.55x, B 0.89-1.49x, C 0.91-1.16x, D 1.14-1.80x, E 0.99-1.14x, F 1.06-1.87x, G 1.42-2.7x, I 1.17-3.3x. Slower than B in "4 jobs of 1 ms, per command" (compiled for plain x86-64).
- size: hundreds of jobs; use: a job takes a few microseconds: **H** (`nats-108`). Gain over A 1.13x, B 1.19-1.20x, C 1.20-1.22x, D 1.65-1.75x, E 1.16x, F 1.89-1.92x, G 1.44-1.49x, I 2.7-2.8x.
- size: hundreds of jobs; use: a job takes about 40 microseconds: **C**. Gain over A 1.11-1.19x, B 1.02-1.04x, D 3.6x, E 2.0x, F 3.8x, G 2.0-2.1x, H 1.62x, I 7.0-7.1x.
- Anything else: **I**, the best over all measured cases without special needs. Gain over A 0.16-162150x. Slower than A in "300 jobs of 40 us, per command" (compiled for plain x86-64).

## Notes

- See the path `number-of-threads-for-a-job` if one large job is to be shared out.
- The time to start and to end the threads is part of the time: this page is about commands that end soon, not about servers.
- Without a job, a pool that is made at the first job costs a few nanoseconds; which of these versions is first there does not matter. Only the threads that are started at once cost much.
- With 4 long jobs the versions that start 2 to 8 threads differ by about as much as two runs do.
- The jobs only calculate. Jobs that wait for a disk can use more threads than there are processors; that was not measured.
