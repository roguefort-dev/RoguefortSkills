# Memory of many results back soon

Problem: Free a large result of 8 parts, each made of many small allocations; what counts is when all memory is free.

Search words: deallocate, destructor, thread pool

## Versions

- **A**: one thread frees all parts
- **B** `clickhouse-081`: a thread for each part. Needs several free threads.
- **C**: four threads share the parts. Needs several free threads.
- **D** `redis-141`: one background thread frees all parts. Needs several free threads.

## Go straight to

- size: about 1,000 pieces in each part: **A**. Gain over B 2.2-2.6x, C 1.73-1.90x, D 1.61-1.63x.
- size: 20,000 pieces or more in each part: **B** (`clickhouse-081`). Gain over A 1.37-4.3x, C 0.95-1.51x, D 1.34-4.4x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `free-many-results` if only the wait of the caller counts.
