# Reader restarted by a queue

Problem: A reader in the background fills a queue of limited size and stops when it is full; decide when it starts again.

Search words: hysteresis, watermark, backpressure, pause, wakeup

## Versions

- **A**: it is started again as soon as one place is free
- **B** `netty-140`: it is started again when half of the queue is free
- **C** `envoy-074`: it is started again when only a quarter of the items is left
- **D**: it is started again when the queue is empty
- **E** `netty-061`: it does not stop at once: it waits up to 100 us for a free place, and only then ends. Not if the reader has to give its thread back while the queue is full.
- **F** `netty-061` + `netty-140`: it waits like E, and once ended it is started again at half full. Not if the reader has to give its thread back while the queue is full.

## Go straight to

- use: each start of the reader costs much (fewest starts of the reader): **E** (`netty-061`). Gain over A 1.00-98740x, B 1.00-11430x, C 1.00-7549x, D 1.00-5667x, F 1.00x.
  - If the reader has to give its thread back while the queue is full: **D**. Gain over A 1.00-159x, B 1.00-2.0x, C 1.00-1.33x.
- use: the reader holds a thread that others need (fewest ms the thread is held): **D**. Gain over A 1.00-4.8x, B 1.00-1.24x, C 1.00-1.07x, E 1.00-9.7x, F 1.00-9.7x.

## Notes

- Nothing was timed: a model counted this, with 20 us for a start and 2 to 50 us for reading or using an item.
- D lets the program wait for the reader once in each round. If the time to read an item varies much, start earlier.
- If the reader is slower than the program, the queue never fills, and all versions do the same.
- E and F are only good while an item is used in less time than they wait. If using one takes longer, they end at each full queue all the same: E then starts again for each free place, like A, and F like B.
