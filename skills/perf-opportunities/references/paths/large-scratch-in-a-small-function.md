# Large scratch in a small function

Problem: A function needs a large work array that must be empty at the start, but short inputs touch few entries of it.

Search words: zeroing

## Versions

- **A**: an array on the stack, cleared at each call
- **B**: an array from the heap, cleared at each call
- **C** `zstd-059`: the caller keeps the array; only as much as this input needs is cleared and used. Not if the caller cannot keep the array between calls.
- **D** `zstd-059`: the caller keeps the array; at the end the function clears the entries that it used. Not if the caller cannot keep the array between calls.

## Go straight to

- size: inputs of about 20 bytes: **D** (`zstd-059`). Gain over A 4.5-68x, B 6.2-628x, C 4.5-4.8x.
  - If the caller cannot keep the array between calls: **A**. Gain over B 1.30-9.2x.
- size: inputs of thousands of bytes: **C** (`zstd-059`). Gain over A 0.96-1.77x, B 0.98-4.5x, D 1.29-1.36x.
  - If the caller cannot keep the array between calls: **A**. Gain over B 1.02-2.5x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- One array for each thread, and one more for each level if the function calls itself. In D the array must be empty at the first call, and every way out of the function must clear the entries, also after an error.
- The heap of Windows can take the pages of a freed block back at each call. B then costs many times as much; whether this happens depends on what else is on the heap.
