# Rows sent to several consumers

Problem: Several threads take batches of rows apart and pass each row to one of many queues, which are read by other threads.

Search words: exchange, mutex

## Versions

- **A**: each producer hands over every piece of a batch by itself and wakes the consumer while it still holds the lock
- **B** `rocksdb-159`: the same, but the lock is free before the consumer is woken
- **C** `kafka-039` + `rocksdb-159`: the pieces of a batch for one consumer go into its queue under one lock with one wake-up
- **D** `duckdb-127`: each producer collects the rows for each queue and hands them over when there are 1,024. Not if a row must go to its consumer at once.
- **E** `duckdb-127` + `rocksdb-159`: the same, but the lock is free before the consumer is woken. Not if a row must go to its consumer at once.
- **F** `duckdb-127` + `rocksdb-159`: the same with 8,192 rows. Not if a row must go to its consumer at once.
- **G** `duckdb-127` + `rocksdb-159`: the limit is an eighth of the rows that are expected for a queue, up to 8,192. Not if a row must go to its consumer at once.

## Go straight to

- size: any: **E** (`duckdb-127` + `rocksdb-159`). Gain over A 1.73-66x, B 1.65-62x, C 1.41-27x, D 1.01-1.39x, F 1.23-6.0x, G 1.35-1.91x.
  - If a row must go to its consumer at once: **C** (`kafka-039` + `rocksdb-159`). Gain over A 0.90-2.5x, B 0.86-2.4x. Slower than B in "batches of 64 rows, 4 queues" (compiled for plain x86-64).

## Notes

- See the path `one-queue-for-all-workers` if every job may go to any worker.
- Rows that are still being collected must be sent at the end, and after a time limit if the source can pause.
- With 64 queues no queue got 8,192 rows from one producer here, so F sent everything at the end and the consumers waited.
- The wake-up is left out in all versions if no consumer waits.
- Measured with rows of 8 bytes, 4 producers and 4 consumers on cores of their own. A queue has no limit here; add one if the producers can be faster for long.
- With one queue for each consumer A, B and C send the same pieces, and which of them is first changes from run to run. C gains with several queues for each consumer.
- Not exactly the same result: within the order in which the rows of different producers arrive.
