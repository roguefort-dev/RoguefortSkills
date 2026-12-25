# Hash of fixed size key

Problem: Work out SHA-1 of a key of fixed length with a constant text behind it, as in the answer to a WebSocket request.

Search words: precompute, padding, message schedule

## Versions

- **A**: key and text are joined in a new buffer, padded, and hashed block by block
- **B**: a hash object: one call for the key, one for the text, one to finish
- **C** `uws-013`: the blocks with text, padding and length are finished constants; only the words of the key are filled in
- **D** `uws-013`: the same, and for a block without any byte of the key the expanded words of all rounds are a constant table too

## Go straight to

- shape: key and text need two blocks, the second one is constant; use: rounds in plain code: **D** (`uws-013`). Gain over A 2.5-3.0x, B 1.42-1.59x, C 1.31-1.50x.
- shape: key and text need two blocks, the second one is constant; use: rounds with the SHA instructions of the processor: **D** (`uws-013`). Gain over A 6.8-8.3x, B 2.6-2.7x, C 1.83-1.91x.
- shape: key and text fit into one block: **C** (`uws-013`). Gain over A 2.4-8.9x, B 1.16-1.81x.
- Anything else: **C** (`uws-013`), the best over all measured cases without special needs. Gain over A 1.92-8.9x.

## Notes

- C and D are right only for one length of the key. Test the length first and send other keys to the general code.
