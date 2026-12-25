# Attempts that abort each other

Problem: Several threads change shared data without a lock; when two attempts overlap one of them is thrown away and must be done again; when does it try again?

Search words: transactional memory, htm, backoff, optimistic, retry

## Versions

- **A**: the thrown away attempt begins again at once; after 20 failures the thread takes a lock that throws away all other attempts
- **B**: the same, but the lock is taken after 10 failures
- **C**: the same fixed pause after each failure, the lock after 20
- **D** `curl-157`: a pause of random length after each failure, always from the same range; the lock after 20
- **E**: the pause doubles with each failure (up to a limit), without a random part. Not if a single operation may not take many times as long as the others.
- **F** `haproxy-124`: a random pause that doubles with each failure, up to a limit; the lock after 20. Not if a single operation may not take many times as long as the others.
- **G** `haproxy-124`: the same with the lock after 10 failures. Not if a single operation may not take many times as long as the others.
- **H** `haproxy-124`: as F, but the first repetition comes at once. Not if a single operation may not take many times as long as the others.
- **I**: no attempts without the lock: every operation takes it

## Go straight to

- hits: all overlaps collide; rate: up to about 2,000 cycles of other work between two operations (fewest cycles for an operation): **I**. Gain over A 1.19-4.5x, B 1.06-2.8x, C 1.00-2.2x, D 1.00-2.5x, E 1.01-1.72x, F 1.01-1.71x, G 1.01-1.72x, H 1.04-2.0x.
- hits: all overlaps collide; rate: about 20,000 cycles of other work between two operations (fewest cycles for an operation): **I**. Gain over A 1.00-1.23x, B 1.00-1.12x, C 1.00-1.10x, D 1.00-1.12x, E 1.00-1.06x, F 1.00-1.04x, G 1.00-1.04x, H 1.00-1.18x.
- hits: about 1 of 10 overlaps collides; threads: 2 to 8 (fewest cycles for an operation): **A**. Gain over B 1.00x, C 1.00-1.04x, D 1.00-1.04x, E 1.00-1.11x, F 1.00-1.10x, G 1.00-1.10x, H 1.00-1.03x, I 1.00-3.2x.
- hits: about 1 of 10 overlaps collides; threads: 32; rate: about 500 cycles of other work between two operations (fewest cycles for an operation): **H** (`haproxy-124`). Gain over A 5.4x, B 5.6x, C 1.51x, D 4.7x, E 1.03x, F 1.04x, G 1.03x, I 5.3x.
  - If a single operation may not take many times as long as the others: **C**. Gain over A 3.6x, B 3.7x, D 3.1x, I 3.5x.
- hits: about 1 of 10 overlaps collides; threads: 32; rate: 2,000 cycles of other work or more (fewest cycles for an operation): **A**. Gain over B 1.00-1.27x, C 1.00-1.02x, D 1.00-1.03x, E 0.99-1.08x, F 1.00-1.08x, G 1.00-1.08x, H 1.00-1.04x, I 1.01-4.1x.
- use: the slowest single operation counts; hits: all overlaps collide; threads: 2 (fewest cycles): **I**. Gain over A 3.1-7.5x, B 1.73-4.0x, C 1.40-1.84x, D 1.61-1.92x, E 2.1-73x, F 2.7-42x, G 2.7-42x, H 3.2-598x.
- use: the slowest single operation counts; hits: all overlaps collide; threads: 8 to 32; rate: up to about 2,000 cycles of other work between two operations (fewest cycles): **B**. Gain over A 0.87-1.29x, C 1.59-3.7x, D 1.55-4.1x, E 97-336x, F 116-402x, G 28-106x, H 131-481x, I 1.77-7.7x. Slower than A in "32 threads, all overlaps collide, 500 cycles between: longest time".
- use: the slowest single operation counts; hits: all overlaps collide; threads: 8 to 32; rate: about 20,000 cycles of other work between two operations (fewest cycles): **I**. Gain over A 1.59-5.3x, B 1.18-3.0x, C 2.5-6.8x, D 2.6-4.9x, E 62-195x, F 9.6-227x, G 9.6-105x, H 11-342x.
- use: the slowest single operation counts; hits: about 1 of 10 overlaps collides (fewest cycles): **A**. Gain over B 1.00-5.1x, C 1.20-3.5x, D 1.11-4.0x, E 1.27-97x, F 1.59-70x, G 1.59-31x, H 1.58-76x, I 1.21-25x.

## Notes

- See the path `stack-shared-by-threads` if the change is a single compare-and-swap on one word.
- See the path `attempts-that-may-never-succeed` if a failure does not come from another thread.
- See the path `steps-of-a-transaction-that-may-fail` if it is a transaction of a database.
- Nothing was timed: a model counted cycles. Assumed: 150 to 250 cycles for an attempt or for the work under the lock, 150 until a thread goes on after a failure, 100 to pass the lock on, pauses in steps of 40, and a processor for each thread. Measure the share of overlaps that collide before you choose.
- In E to H one thread often gets many turns in a row while the others pause: the sum is good, but one operation can last hundreds of thousands of cycles and more.
- If few overlaps collide, I is mostly the slowest, because it lets only one thread work at a time.
- Not exactly the same result: within the order in which the threads get their turn.
