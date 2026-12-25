# Expired hot key

Problem: Many threads ask for one cached value; it expires, and getting it again takes long.

Search words: single flight, thundering herd, refresh, stale, coalesce

## Versions

- **A**: each thread that finds the value expired fetches it
- **B** `varnish-144`: one thread fetches, and the others wait for it
- **C** `varnish-144` + `nginx-073`: a helper fetches, and all get the old value meanwhile. Not if a value past its time must never be handed out.
- **D** `varnish-144` + `h2o-062`: the first thread that comes in the last quarter of the life fetches; the others still use the value
- **E** `varnish-144` + `varnish-076`: one thread fetches; a failure is remembered for a short time and answers all that wait. Not if each request must ask an origin that has just failed.
- **F** `varnish-144` + `varnish-075`: a marker says that the answer cannot be shared, so nobody waits for another thread's fetch

## Go straight to

- use: requests that wait; hits: the origin answers (fewest requests): **C** (`varnish-144` + `nginx-073`). Gain over A 30x, B 30-31x, D 6.0x.
  - If a value past its time must never be handed out: **D** (`varnish-144` + `h2o-062`). Gain over A 5.0x, B 5.0-5.2x.
- use: fetches from the origin; hits: the origin answers (fewest fetches in): **C** (`varnish-144` + `nginx-073`). Gain over A 8.0x, B 1.00-1.03x, D 1.37x.
  - If a value past its time must never be handed out: **B** (`varnish-144`). Gain over A 7.7-8.0x, D 1.32-1.37x.
- use: age of the oldest value; hits: the origin answers:
  - Compiled for plain x86-64: **A**. Gain over B 1.00x, C 1.14x, D 0.98x.
  - Compiled with AVX-512 allowed: **D** (`varnish-144` + `h2o-062`). Gain over A 1.13x, B 1.13x, C 1.27x.
- use: longest wait; hits: the origin fails: **E** (`varnish-144` + `varnish-076`). Gain over B 194-200x.
  - If each request must ask an origin that has just failed: **B** (`varnish-144`).
- use: fetches from the origin; hits: the origin fails (fewest fetches in): **E** (`varnish-144` + `varnish-076`). Gain over B 8.0-8.3x.
  - If each request must ask an origin that has just failed: **B** (`varnish-144`).
- use: answers given; hits: the answers cannot be shared (most answers in): **A**. Gain over B 7.5-7.6x, F 1.00-1.01x.
- use: longest wait; hits: the answers cannot be shared: **A**. Gain over B 134-198x, F 1.54-1.58x.
- Anything else: **B** (`varnish-144`), the best over all measured cases without special needs. Gain over A 0.01-1.00x. Slower than A in "8 threads ask for a value good for 20 ms, the answers cannot be shared: longest wait" (compiled for plain x86-64).

## Notes

- See the path `requests-for-a-flush-from-many-callers` if the shared work is a flush that must cover each request.
- See the path `first-loads-into-a-new-map` if many different entries are missing because the map is new, not one value that expired.
- If the early fetch of D fails, test the time of the old value again before it is handed out.
- In F the marker must end after a while, because a later answer may be one that can be shared.
- Not exactly the same result: within the age of the value and of a failure: C hands out a value past its time, E a failure of a moment ago.
