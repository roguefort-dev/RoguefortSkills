# Short scratch in each call

Problem: A function that is called very often needs some working memory for numbers in each call.

Search words: thread-local, alloca, small buffer

## Versions

- **A**: memory from the heap in each call
- **B**: memory from the heap in each call, cleared before use
- **C** `nginx-054`: an array on the stack up to 1,024 numbers, above that the heap
- **D** `abseil-107`: an array on the stack in one of a few sizes, above the largest the heap
- **E** `haproxy-067`: one buffer for each thread that grows and stays. Not if the function can be called again while it still uses the memory.
- **F** `duckdb-078`: one buffer that is made before the loop and handed in. Not if the callers cannot hand the memory in.

## Go straight to

- size: up to 1,000 numbers of 4 bytes: **C** (`nginx-054`). Gain over A 1.23-4.1x, B 1.70-4.4x, D 0.97-1.02x, E 0.94-1.10x, F 0.87-1.04x. Slower than F in "reverse 1000 numbers" (compiled with AVX-512).
- size: some calls need more than fits on the stack: **E** (`haproxy-067`). Gain over A 1.04-4.2x, B 1.31-5.1x, C 1.05-4.4x, D 1.04-4.1x, F 0.91-1.17x.
  - If the function can be called again while it still uses the memory: **F** (`duckdb-078`). Gain over A 1.03-3.6x, B 1.30-4.4x, C 1.04-3.8x, D 1.03-3.5x.
    - If the callers cannot hand the memory in: **A**. Gain over B 1.20-1.26x, C 0.92-1.04x, D 0.93-1.00x.
- Anything else: **D** (`abseil-107`), the best over all measured cases without special needs. Gain over A 1.00-4.1x.

## Notes

- See the path `object-with-room-for-the-most` if the memory belongs to an object.
- See the path `several-buffers-in-one-call` if one call needs several buffers.
- See the path `large-scratch-in-a-small-function` if the memory must be empty at the start of each call.
- The buffers of E and F keep the size of the largest call.
- A stack array of fixed size needs a check of the length before it is used, and room on the stack in deep calls.
- How dear a large block from the heap is differs from run to run by several times, as the heap keeps it or gives it back to the system.
