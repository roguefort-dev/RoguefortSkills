# One ring for several senders

Problem: Several threads send small messages through one ring.

Search words: mpsc, ring buffer, variable length, compare-and-swap

## Versions

- **A**: a lock around claiming a place, filling it and announcing it
- **B**: a place is claimed with compare-and-swap; a sender waits until all before it have announced theirs
- **C** `folly-130`: a place is claimed with one atomic addition, still announced in turn
- **D** `folly-130` + `crossbeam-044`: a place is claimed with one atomic addition, and a mark on the slot announces it
- **E**: a place is claimed with one atomic addition; whoever can moves the common position on
- **F** `netty-034`: the same marks, 8 places claimed with one addition. Not if a sender has only one message ready at a time.
- **G** `crossbeam-044`: the slot says whether it is free, then compare-and-swap
- **H** `seastar-110`: a ring of its own for each sender; the reader visits all of them. Not if all messages must stand in one common order.

## Go straight to

- threads: 1 sender, 1 reader: **H** (`seastar-110`). Gain over A 1.30-6.1x, B 1.05-6.0x, C 1.03-7.0x, D 0.98-2.7x, E 1.15-14x, F 1.33-1.49x, G 1.08-2.1x.
  - If all messages must stand in one common order: **G** (`crossbeam-044`). Gain over A 1.16-2.9x, B 0.98-2.9x, C 0.96-3.3x, D 0.84-1.37x, E 1.07-6.5x, F 0.70-1.23x. Slower than D in "1 senders, 200 ns between messages" (compiled with AVX-512), F in "1 senders, without a pause" (compiled with AVX-512).
- threads: 2 or more senders, 1 reader; rate: messages without a pause: **H** (`seastar-110`). Gain over A 30-64x, B 43-92x, C 31-48x, D 9.3-14x, E 40-59x, F 1.34-5.4x, G 23-44x.
  - If all messages must stand in one common order: **F** (`netty-034`). Gain over A 5.8-44x, B 8.3-37x, C 5.8-27x, D 2.1-11x, E 7.6-36x, G 4.3-26x.
    - If a sender has only one message ready at a time: **D** (`folly-130` + `crossbeam-044`). Gain over A 2.5-6.9x, B 3.4-9.9x, C 2.6-5.2x, E 3.2-6.4x, G 2.0-4.7x.
- threads: 2 or more senders, 1 reader; rate: some hundred ns between messages:
  - Compiled for plain x86-64: **D** (`folly-130` + `crossbeam-044`). Gain over A 1.35-4.8x, B 0.91-1.73x, C 1.20-1.61x, E 1.43-1.79x, F 0.88-1.50x, G 1.13-1.55x, H 0.86-1.51x. Slower than F in "7 senders, 200 ns between messages" (compiled for plain x86-64), H in "7 senders, 200 ns between messages" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B**. Gain over A 1.12-2.5x, C 1.07-1.80x, D 1.01-1.36x, E 1.14-2.3x, F 0.97-1.30x, G 1.10-1.79x, H 0.84-1.36x. Slower than H in "4 senders, 200 ns between messages" (compiled with AVX-512).
- threads: 2 or more senders, 3 readers that each read every message: **D** (`folly-130` + `crossbeam-044`). Gain over C 0.94-3.2x, E 1.13-5.3x.
- threads: more threads than processors: **D** (`folly-130` + `crossbeam-044`). Gain over C 1.00-98x, E 1.09-3.0x.
- Anything else: **D** (`folly-130` + `crossbeam-044`), the best over all measured cases without special needs. Gain over A 1.03-6.9x.

## Notes

- See the path `commands-of-several-threads-under-a-deadline` if the reader has a deadline.
- See the path `one-queue-for-all-workers` if one thread sends and several take the messages.
- See the path `queue-between-two-threads` if there is only one sender.
- See the path `small-messages-through-a-ring` if there is one sender and the question is where the messages lie.
- See the path `parts-of-a-ring-that-end-out-of-order` if a sender claims several places at once, or some need much longer than others.
- Look whether the ring is full before you claim a place with an atomic step (`libuv-044`): threads that are refused again and again otherwise slow each other down, and an addition that is taken back can hand out a place twice.
- Not exactly the same result: within the order between messages of different senders; those of one sender stay in order.
