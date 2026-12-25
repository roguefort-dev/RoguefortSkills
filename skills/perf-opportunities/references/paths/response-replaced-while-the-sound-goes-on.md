# Response replaced while the sound goes on

Problem: Replace the long response of a convolution in blocks while sound runs through it, without a block that takes too long.

Search words: crossfade, partitioned convolution, reverb, real-time

## Versions

- **A**: all parts of the new response are transformed in one block
- **B** `aeron-033`: one part for each block; the old parts stay until their turn comes. Not if old and new parts must never be heard together.
- **C** `aeron-033`: as many parts for each block as are needed to be ready after 32 blocks. Not if old and new parts must never be heard together.
- **D** `redis-140`: a second thread transforms all parts and hands them over through an atomic flag. Needs several free threads.

## Go straight to

- use: the slowest block: **D** (`redis-140`). Gain over A 5.9-23x, B 1.01-1.29x, C 1.25-1.68x.
  - On one thread: **B** (`aeron-033`). Gain over A 4.8-23x, C 1.00-1.66x.
    - If old and new parts must never be heard together: **A**.
- use: blocks until the whole new response is heard (fewest blocks): **A**.

## Notes

- See the path `long-response-under-a-deadline` if the response stays the same and the convolution itself is slow.
- D needs memory for a second response. The thread that plays the sound must not free the old one: give it back to the other thread.
- The other thread kept a core of its own busy here. If it shares the core with the sound, it can delay a block.
- A sudden switch can be heard as a click: fade between the old and the new output.
- The time of each block is the lowest of 7 runs, so delays by the system are not in it.
- Not exactly the same result: within the blocks right after the change: A and D switch from one block to the next, B and C play a mixture of the old and the new response for a while.
