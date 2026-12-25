# Load seen by all cores

Problem: Each core stores its load after every reply and needs the largest load of all cores.

Search words: load balancing, false sharing, per-core, scheduler

## Versions

- **A**: the slots of all cores side by side; all are read each time
- **B** `rocksdb-187`: each slot on cache lines of its own; all are read each time
- **C** `rocksdb-187` + `haproxy-046`: one core reads all slots once in an interval and stores the largest; the others read that. Not if the largest load must be the one of this moment.
- **D** `rocksdb-187` + `haproxy-046`: the same, and each core asks the clock only at every 16th update. Not if the largest load must be the one of this moment.
- **E** `rocksdb-187` + `jemalloc-008`: a shared largest value that is written only when the own change can alter it. Not if a wrong largest load may not stay when two cores change theirs at the same moment.

## Go straight to

- threads: 1: **D** (`rocksdb-187` + `haproxy-046`). Gain over A 1.33-1.72x, B 1.31-1.67x, C 1.82-7.1x, E 1.32-2.4x.
  - If the largest load must be the one of this moment: **A**. Gain over B 0.94-1.03x, E 0.99-1.38x.
- threads: 4 or more: **D** (`rocksdb-187` + `haproxy-046`). Gain over A 1.63-19x, B 1.75-38x, C 1.45-4.5x, E 1.24-3.8x.
  - If the largest load must be the one of this moment: **E** (`rocksdb-187` + `jemalloc-008`). Gain over A 1.31-6.1x, B 1.41-10x.
    - If a wrong largest load may not stay when two cores change theirs at the same moment: **A**. Gain over B 0.90-2.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In E two cores can change the largest value at the same moment; then a wrong one stays until a later change repairs it, however long that takes.
- In C and D the largest load is only taken anew when some core stores its load after the interval.
- Not exactly the same result: within how old the largest load may be.
