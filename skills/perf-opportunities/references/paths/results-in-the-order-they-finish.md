# Results in the order they finish

Problem: Take the results of many tasks of an event loop in the order in which they finish.

Search words: futures, as completed, wakeup, async

## Versions

- **A**: for each result a new wait is set up on all tasks that are left
- **B**: the same, but all that is done after a wait is taken before the next one
- **C** `cpython-155`: each task gets one callback that puts it into a queue
- **D** `cpython-155` + `seastar-090`: the same, and tasks that are done already are taken at once
- **E**: the flags of all tasks are looked at after each round of the loop
- **F** `curl-015`: a finished task sets its bit in a word, and the set bits are visited

## Go straight to

- size: up to about 64 tasks: **E**. Gain over A 1.72-8.1x, B 1.00-7.5x, C 1.41-3.0x, D 0.99-3.0x, F 1.04-2.9x.
- size: about 1,000 tasks; hits: none is done before the wait begins: **C** (`cpython-155`). Gain over A 15-38x, B 10-39x, D 1.00-1.04x, E 1.41-4.2x, F 1.09-1.15x.
- size: about 1,000 tasks; hits: most are done before the wait begins: **E**. Gain over A 7.7-11x, B 1.00-1.97x, C 2.3-2.6x, D 0.96-1.21x, F 0.97-1.26x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 1.72-11x.

## Notes

- The look at all flags (E) needs a loop that calls you after each round.
- Not exactly the same result: within the order of results that finish in the same round of the loop or were done before the wait began.
