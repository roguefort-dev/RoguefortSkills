# Free many results

Problem: Free a large result of 8 parts, each made of many small allocations; what counts is how soon the caller can go on.

Search words: background free, destructor, thread pool

## Versions

- **A**: the caller frees all parts itself
- **B** `clickhouse-081`: a thread for each part, the caller waits for all of them. Needs several free threads.
- **C**: four threads share the parts, the caller waits. Needs several free threads.
- **D** `redis-141`: the parts are handed to a background thread, the caller goes on at once. Needs several free threads.

## Go straight to

- size: any; use: the caller must go on soon: **D** (`redis-141`). Gain over A 5.9-2514x, B 15-1792x, C 11-2103x.
  - On one thread: **A**.

## Notes

- See the path `memory-of-many-results-back-soon` if the memory itself must be free soon.
- The background thread needs about as long as the caller would; until then the memory is still in use.
