# Numbers wrapped in objects

Problem: Hand each number of a stream to an interface that wants a pointer to an object with the number in it.

Search words: boxing, reference count, scalar

## Versions

- **A**: a new object for each number
- **B** `caffeine-032`: a table with 1,024 slots; the hash of the number gives the slot, and the object there is used again if it holds the same number. Not if a receiver changes the objects or compares them by their address.
- **C** `caffeine-032`: the same table with 16,384 slots. Not if a receiver changes the objects or compares them by their address.
- **D** `redis-067`: fixed objects for all numbers below 10,000, made at the start, and new objects for the rest. Not if a receiver changes the objects or compares them by their address.

## Go straight to

- hits: about 9 of 10 numbers or more are small whole numbers: **D** (`redis-067`). Gain over A 4.3-11x, B 2.4-3.3x, C 0.91-1.32x.
  - If a receiver changes the objects or compares them by their address: **A**.
- hits: a few numbers are frequent, many are rare: **D** (`redis-067`). Gain over A 1.53x, B 1.78-1.82x, C 1.11x.
  - If a receiver changes the objects or compares them by their address: **A**.
- hits: all numbers are different: **A**. Gain over B 1.17-1.19x, C 1.16x, D 0.99-1.02x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The tables serve one thread here. Several threads need atomic counts, which cost more.
