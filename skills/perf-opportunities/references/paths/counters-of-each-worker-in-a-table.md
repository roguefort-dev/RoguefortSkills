# Counters of each worker in a table

Problem: Keep the current amount and the peak for each worker, for a report that is seldom read.

Search words: metrics, gauge, per-thread, false sharing

## Versions

- **A**: a table under a mutex; each change locks it
- **B** `datafusion-109`: the table is locked for reading, the counters are changed with atomic operations
- **C** `datafusion-109`: atomic counters, each worker holds a direct reference to its own
- **D** `duckdb-137`: each worker counts in variables of its own and adds them to the table after some dozens of chunks

## Go straight to

- threads: any: **D** (`duckdb-137`). Gain over A 5.6-32x, B 9.8-30x, C 1.12-4.3x.

## Notes

- See the path `memory-reserved-from-a-shared-pool` if the memory must also stay below a limit.
- Not exactly the same result: within the moment of the report: D hands its numbers over now and then.
