# Stages behind a queue

Problem: Send every item through two stages, in order; the second stage may run on another thread.

Search words: spsc, ring buffer

## Versions

- **A**: one thread does both stages of an item, then takes the next one
- **B**: the item is handed to a second thread, and the first one waits for the answer. Needs several free threads.
- **C** `mgba-211`: a queue with one place between the threads: the next item is prepared while the last one is worked on. Needs several free threads.
- **D** `pcsx2-051`: a queue with 3 places. Needs several free threads.
- **E** `pcsx2-035`: a queue with 32 places. Needs several free threads.
- **F** `pcsx2-035`: a queue with 1,024 places, more than the largest burst holds. Needs several free threads. Takes more memory.
- **G** `zstd-133`: a ring of 16 buffers that are used again; only two counters pass between the threads, and a thread that waits asks in a loop before it gives its core away. Not if no core may be kept busy with waiting. Needs several free threads.

## Go straight to

- shape: every item costs about the same, 2 us in each stage: **E** (`pcsx2-035`). Gain over A 1.88-1.90x, B 6.1x, C 1.01-1.02x, D 1.01x, F 1.00-1.01x, G 0.99x.
  - On one thread: **A**.
- shape: every item costs about the same, 20 us in each stage, with a buffer of 256 KB: **G** (`zstd-133`). Gain over A 1.87-1.89x, B 2.7x, C 1.22-1.35x, D 1.21-1.34x, E 1.21-1.35x, F 1.20-1.30x.
  - If no core may be kept busy with waiting: **D** (`pcsx2-051`). Gain over A 1.41-1.55x, B 1.99-2.2x, C 1.01x, E 1.00x, F 0.97-0.99x.
    - On one thread: **A**.
- shape: the cost of an item changes at random: **E** (`pcsx2-035`). Gain over A 1.84-1.87x, B 6.1-6.2x, C 1.67-1.82x, D 1.31-1.33x, F 0.99x, G 1.03-1.04x.
  - On one thread: **A**.
- shape: bursts of 200 cheap items, then one long piece of work: **F** (`pcsx2-035`). Gain over A 1.91-1.93x, B 5.2-6.0x, C 1.88-1.91x, D 1.91x, E 1.78-1.80x, G 1.88-1.94x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `small-messages-through-a-ring` if the second thread is settled, and the form of the messages in the ring is open.
- With even stages of 2 us C to G are equally fast: take the simplest queue.
- G waits in a loop, which keeps a core busy while there is nothing to do; the queues put a waiting thread to sleep. How much of the gain of G comes from that was not measured.
- More places cost memory, and an item waits longer in the queue. A queue without a limit grows as long as the second stage is slower.
- One thread puts in and one takes out. With more threads behind the queue the order is lost.
