# Steps of a transaction that may fail

Problem: Store many items in a database when a step can fail for a reason that passes, such as a lock that is held by somebody else.

Search words: retry, savepoint, deadlock

## Versions

- **A**: a transaction for each item; after a failure the item is tried again
- **B** `disruptor-048`: a transaction for 1,000 items; after a failure the same batch is tried again
- **C** `disruptor-048` + `aeron-029`: the same with 100 items
- **D** `disruptor-048` + `aeron-029`: the same with 10 items
- **E** `disruptor-048`: up to 1,000 items; half as many after a failure, twice as many after a success
- **F** `sqlite-171`: 1,000 items; after a failure the items of this batch go one by one
- **G** `sqlite-171`: 100 items; after a failure the items of this batch go one by one

## Go straight to

- rate: no failure or at most 1 step in 10,000: **E** (`disruptor-048`). Gain over A 37-39x, B 1.00-1.01x, C 1.28-1.35x, D 4.6-4.8x, F 1.00-5.0x, G 1.35-1.68x.
- rate: 1 step in 1,000 to 1 in 100 fails: **C** (`disruptor-048` + `aeron-029`). Gain over A 18-28x, B 1.28x, D 2.3-3.4x, E 1.10-1.14x, F 19-20x, G 3.9-12x.
- rate: 1 step in 10 fails: **D** (`disruptor-048` + `aeron-029`). Gain over A 6.3x, E 1.49x, F 6.3x, G 6.3x.
- Anything else: **E** (`disruptor-048`), the best over all measured cases without special needs. Gain over A 4.2-39x.

## Notes

- Nothing was timed: the times are counted with 200 us for a commit, 20 us for a cancelled transaction and 5 us for each item. Failures are independent of each other.
- A fixed batch that is large for the rate of failures hardly ever gets through: 1,000 items at 1 in 100, and 100 items at 1 in 10. E finds the size by itself.
- An item that fails every time stops A to E for ever: count the tries and put such an item aside.
- Only the database may change within the transaction. Mails, files and counters outside it would happen again with each try.
- Only storing an item can fail in the count, never the commit itself.
