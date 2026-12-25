# Waiting requests that are cancelled

Problem: Take cancelled requests out of a queue and hand out the rest in order.

Search words: lazy deletion, tombstone, intrusive, linked list, semaphore

## Versions

- **A**: the queue is searched from its head for the record, which is removed
- **B**: each record has a rising number; the queue is searched by halves for it, reading the numbers in the records
- **C**: the same, and the place that the difference of the numbers gives is tried first
- **D**: the same search by halves, with the numbers beside the pointers in the queue
- **E** `redis-058`: the record is only marked, and passed over when it reaches the head. Not if the record of a cancelled request must be free at once.
- **F** `envoy-044`: links to the neighbours stand in the record, so that it is taken out without a search
- **G** `nats-159`: the number of the record minus the first number is its place in the queue, which is emptied

## Go straight to

- rate: every request is cancelled: **F** (`envoy-044`). Gain over A 1.05-65x, B 3.4-60x, C 2.4-57x, D 4.0-170x, E 1.00-5.1x, G 1.25-5.8x.
- rate: about 1 in 100 is cancelled:
  - Compiled for plain x86-64: **E** (`redis-058`). Gain over A 1.44-13x, B 1.10-2.9x, C 1.11-3.1x, D 1.46-7.4x, F 1.78-3.8x, G 1.11-1.21x.
    - If the record of a cancelled request must be free at once: **G** (`nats-159`). Gain over A 1.30-11x, B 0.99-2.4x, C 0.99-2.6x, D 1.31-6.2x, F 1.59-3.1x.
  - Compiled with AVX-512 allowed: **G** (`nats-159`). Gain over A 1.37-13x, B 1.05-3.3x, C 1.06-3.2x, D 1.37-7.6x, E 0.98-1.27x, F 1.76-3.9x.
- Anything else: **F** (`envoy-044`), the best over all measured cases without special needs. Gain over A 0.78-65x. Slower than A in "1000 wait, 1 in 100 cancelled, any order, filled and emptied too" (compiled with AVX-512).

## Notes

- In E and G the place of a cancelled request stays taken until it reaches the head. If the first one waits for a very long time, the queue keeps growing.
- In F all changes of a record and its neighbours have to happen under the lock of the queue.
- A request that was already handed out must not be cancelled any more. Test this first: F and G would damage the queue.
- In F the next request is found through a link in the record before it. If the records lie anywhere in memory, each step waits for memory.
