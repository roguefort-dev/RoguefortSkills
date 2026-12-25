# Search for a victim queue

Problem: A thread without work looks through the queues of the other threads for a task to take.

Search words: work stealing, victim selection, random, idle, scheduler

## Versions

- **A**: a random queue for each look; the same one may come again, also the own one
- **B**: a random queue among the others; each is locked before the look
- **C** `onetbb-021`: one random draw among the others; the length is read first, and only a queue with tasks is locked
- **D**: all queues in order, from the first one
- **E** `mimalloc-052`: all queues in order, from the thread's own number on
- **F** `highway-013`: all queues, each thread with a step of its own that has no common factor with the number of queues
- **G** `highway-013`: all queues, with a random start and a random step that has no common factor with the number of queues
- **H** `tokio-004`: one bit for each queue that has tasks; the lowest set bit is taken. Not if there are more than 64 queues, or no place that every push and every last pop can write to.
- **I** `tokio-004`: the same bits, searched from a random place on. Not if there are more than 64 queues, or no place that every push and every last pop can write to.

## Go straight to

- use: one thread searches, nobody else works on the queues: **H** (`tokio-004`). Gain over A 1.82-12x, B 2.0-21x, C 1.91-12x, D 1.27-2.1x, E 1.40-3.5x, F 1.88-4.8x, G 1.64-5.3x, I 1.07-1.25x.
  - If there are more than 64 queues, or no place that every push and every last pop can write to: **D**. Gain over A 1.11-6.0x, B 1.20-11x, C 1.16-6.2x, E 0.94-1.77x, F 1.27-2.5x, G 1.07-2.7x.
- threads: 8; use: all tasks lie in one queue: **D**. Gain over A 1.16-1.21x, B 1.59-2.6x, C 1.15-1.21x, E 1.01-1.06x, F 1.01-1.07x, G 1.10-1.16x, H 1.10-1.18x, I 1.15-1.22x.
- threads: 8; use: 64 queues, tasks in 8 or in all of them: **E** (`mimalloc-052`). Gain over A 1.23-2.4x, B 2.5-2.9x, C 1.24-2.4x, D 7.5-28x, F 1.09-2.1x, G 1.63-2.4x, H 8.4-31x, I 2.6-5.0x.
- Anything else: **E** (`mimalloc-052`), the best over all measured cases without special needs. Gain over A 1.11-3.4x.

## Notes

- With the bits, set the bit after the push. A thread that clears a bit must look at the queue once more, or a task stays unseen.
- The order from the first queue sends all threads to the same queue when many are filled.
- With 8 threads and 64 queues the threads' own numbers lay evenly spread over the queues. If they lie side by side, the threads of F follow each other to the same queue.
- With only one queue the draw among the others has nothing to draw from. Test for that first.
- Not exactly the same result: within the choice of the queue: any task may be taken; A to C can miss a filled queue in one round of draws, the others visit each queue.
