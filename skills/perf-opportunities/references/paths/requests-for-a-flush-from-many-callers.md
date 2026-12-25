# Requests for a flush from many callers

Problem: Many callers ask for the data written so far to be flushed; a flush takes seconds, and its result may serve several of them.

Search words: group commit, fsync, coalesce, single flight

## Versions

- **A**: a flush for each request, one after another
- **B**: requests during a flush share the next one
- **C** `kafka-043`: the same, and a flush waits one second before it starts, so that more requests come together
- **D** `scylladb-024`: the result is used for 5 seconds after its start, and the answer names the time that it covers. Not if everything up to the request must be covered, or the caller cannot work with a time up to which the data is safe.
- **E** `nginx-073`: the last result is given at once with its time; if it is too old, a new flush starts in the background. Not if everything up to the request must be covered, or the caller cannot work with a time up to which the data is safe.

## Go straight to

- use: number of flushes; rate: a request every 2 s or more often (fewest flushes): **D** (`scylladb-024`). Gain over A 3.8-100x, B 2.8-3.0x, C 2.3-3.0x, E 1.00x.
  - If everything up to the request must be covered, or the caller cannot work with a time up to which the data is safe: **C** (`kafka-043`). Gain over A 1.68-33x, B 1.00-1.21x.
- use: number of flushes; rate: a request every 10 s or less often (fewest flushes): **D** (`scylladb-024`). Gain over A 1.08-1.49x, B 1.08-1.46x, C 1.08-1.35x, E 1.00x.
  - If everything up to the request must be covered, or the caller cannot work with a time up to which the data is safe: **C** (`kafka-043`). Gain over A 1.01-1.10x, B 1.01-1.08x.
- use: time that a request waits (fewest s waited): **E** (`nginx-073`). Gain over A 202-5042x, B 16-278x, C 15-301x, D 2.2-187x.
  - If everything up to the request must be covered, or the caller cannot work with a time up to which the data is safe: **B**. Gain over A 1.00-63x, C 0.95-1.49x.

## Notes

- See the path `expired-hot-key` if the shared result is a cached value.
- Nothing was timed: the requests and the flushes were counted in a model, where a flush takes 2 seconds and requests come at random.
- If your code lets a request during a flush take the result of the flush that already runs (`netty-078`), or keeps a result and does not tell its time, it claims data as safe that is not: up to nearly all answers in the model. Go to B, or tell the time as in D.
- In E the time can be as old as the gap between two requests; a caller who needs a newer one has to ask again.
- Not exactly the same result: within the time that is covered: A, B and C cover everything up to the request, D and E tell a time that can be older.
