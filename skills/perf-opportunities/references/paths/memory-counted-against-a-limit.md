# Memory counted against a limit

Problem: Add each allocation and release of several threads to a total, and refuse an allocation that would pass a limit.

Search words: memory accounting, per-thread

## Versions

- **A**: one shared atomic number: add, compare with the limit, take back if it is above
- **B**: one number behind a mutex
- **C** `varnish-109`: each thread reserves 1 MB at a time from the shared number and serves its own changes from it
- **D** `varnish-109`: the same with leases of 64 KB
- **E** `memcached-089`: 16 counters, each with a part of the limit that it takes from the shared number in steps of 1 MB
- **F** `duckdb-137`: each thread has a number of its own and tests against an old sum; only every 64th allocation, or a refusal, adds all numbers up anew. Not if the limit must never be passed.

## Go straight to

- threads: one: **A**. Gain over B 1.34-1.40x, C 1.02-1.57x, D 1.02-1.46x, E 1.26-1.63x, F 1.09-1.17x.
- threads: several; size: up to about 200 bytes for each allocation: **D** (`varnish-109`). Gain over A 6.1-15x, B 55-184x, C 1.01-1.21x, E 1.23-1.30x, F 1.11-1.83x.
- threads: several; size: up to about 100 KB for each allocation: **C** (`varnish-109`). Gain over A 6.2-15x, B 54-164x, D 2.1-5.2x, E 1.06-1.24x, F 1.10-1.80x.
- threads: several; size: up to megabytes for each allocation: **F** (`duckdb-137`). Gain over A 5.6-8.5x, B 49-107x, C 4.2-5.7x, D 5.6-7.9x, E 6.2-8.9x. Requests as large as the reserve go to the shared number each time.
  - If the limit must never be passed: **C** (`varnish-109`). Gain over A 1.28-1.48x, B 11-19x, D 1.29-1.38x, E 1.41-1.55x.
- Anything else: **C** (`varnish-109`), the best over all measured cases without special needs. Gain over A 0.64-15x. Slower than A in "sizes up to 4 MB, 1 threads: ns per change of a thread" (compiled with AVX-512).

## Notes

- A reserve must be much larger than the usual request; a lease smaller than the request brings nothing.
- With a low limit and many threads the reserves are a large part of it: give them back before a request is refused.
- Not exactly the same result: within which requests are refused close to the limit: room that a thread or a shard holds in reserve is not free for the others.
