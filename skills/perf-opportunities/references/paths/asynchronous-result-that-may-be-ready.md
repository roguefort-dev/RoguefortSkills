# Asynchronous result that may be ready

Problem: Hand a result to a caller that may have to wait for it, though it is often there at once.

Search words: future, promise, await, continuation

## Versions

- **A**: each result has a shared block on the heap that both sides point to
- **B** `seastar-089`: the value stands in the result itself; a shared block is made only if somebody must wait

## Go straight to

- rate: at least 9 of 10 results are ready at once: **B** (`seastar-089`). Gain over A 3.3-22x.
- rate: every result comes later: **A**. Gain over B 0.99-1.00x.
- Anything else: **B** (`seastar-089`), the best over all measured cases without special needs. Gain over A 1.00-22x.

## Notes

- See the path `nested-asynchronous-calls` if the cost is a frame for each called function.
- See the path `steps-without-a-wait-between-them` if several steps that never wait hang behind one result.
