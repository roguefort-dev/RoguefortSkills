# Shared map read write mix

Problem: Several threads look up and change entries of one table.

Search words: concurrent map, sharding, read-write lock, striped

## Versions

- **A**: one table behind a mutex
- **B**: one table behind a lock that lets readers in together
- **C** `kafka-103`: 64 tables with a mutex each; the key chooses the table. Not if the whole table must be read or changed in one step.
- **D** `kafka-103` + `nats-114`: readers use a table that never changes; a writer copies the whole table, changes the copy and makes it the current one

## Go straight to

- threads: 1; rate: one write in 2 or in 100 steps: **A**. Gain over B 1.02-1.24x, C 1.13-1.17x, D 0.94-183x.
- threads: 1; rate: one write in 10,000 steps: **D** (`kafka-103` + `nats-114`). Gain over A 1.16-1.22x, B 1.17-1.24x, C 1.34-1.41x.
- threads: 8; rate: one write in 2 steps: **C** (`kafka-103`). Gain over A 4.8-16x, B 6.4-19x, D 8.5-155x.
  - If the whole table must be read or changed in one step: **A**. Gain over B 1.19-1.33x, D 1.32-10x.
- threads: 8; rate: one write in 100 steps: **C** (`kafka-103`). Gain over A 6.9-22x, B 4.3-14x, D 1.04-13x.
  - If the whole table must be read or changed in one step: **D** (`kafka-103` + `nats-114`). Gain over A 1.62-7.0x, B 0.97-4.3x.
- threads: 8; rate: one write in 10,000 steps: **D** (`kafka-103` + `nats-114`). Gain over A 48-116x, B 25-56x, C 2.3-15x.
- Anything else: **D** (`kafka-103` + `nats-114`), the best over all measured cases without special needs. Gain over A 0.01-116x. Slower than A in "4,096 entries, 1 threads, one write in 2 steps" (compiled for plain x86-64).

## Notes

- See the path `copy-of-a-whole-hash-table` to make the copy of the table.
- See the path `updates-of-a-shared-map` if nearly every step changes an entry.
- See the path `table-that-many-threads-read` if keys are only added.
- D: writers wait for each other during the copy, so no change gets lost. Each reader keeps the copy that it looked at last, and its memory is free only when the last reader moves on.
- The cost of a write in D grows with the table; measured up to 4,096 entries.
- Measured with a cheap hash and the threads busy with nothing else. With more work between two steps the locks wait less.
