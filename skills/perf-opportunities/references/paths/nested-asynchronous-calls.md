# Nested asynchronous calls

Problem: Await a function that awaits another one, five levels deep, when every result is ready at once.

Search words: coroutine, tail call, state machine

## Versions

- **A**: each called function gets a frame of its own on the heap
- **B** `seastar-099`: the frame of a called function is a part of the frame of its caller

## Go straight to

- size: any: **B** (`seastar-099`). Gain over A 104-127x.

## Notes

- See the path `asynchronous-result-that-may-be-ready` if the cost is the shared block behind each result.
- See the path `steps-without-a-wait-between-them` if the steps follow each other instead of being nested.
- A function that calls itself, or one chosen at run time, still needs a frame on the heap.
