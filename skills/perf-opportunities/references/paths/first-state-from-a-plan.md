# First state from a plan

Problem: Bring the state of a machine back to its start: all zero except some bits.

Search words: memset, memcpy

## Versions

- **A**: all is cleared, then the bits are set one by one
- **B** `ppsspp-047`: one copy of a finished template. Takes more memory.
- **C** `lz4-053`: only the words that can be read at once are cleared, then the bits are set one by one. Not if any word may be read before it was written.
- **D** `vectorscan-100`: a list made in advance of word numbers and values is stored. Not if any word may be read before it was written.

## Go straight to

- size: up to about 1 KB; use: at most one word in 20 can be read at once: **D** (`vectorscan-100`). Gain over A 0.99-5.0x, B 0.98-1.44x, C 0.93-4.6x.
  - If any word may be read before it was written: **B** (`ppsspp-047`). Gain over A 0.83-4.9x. Slower than A in "1024 B, one word in 200 open, 3 bits on: ns per start" (compiled with AVX-512).
    - If memory is tight: **A**.
- size: up to about 1 KB; use: a third of the words or more can be read at once: **B** (`ppsspp-047`). Gain over A 0.99-3.7x, C 1.01-6.0x, D 0.98-6.4x.
  - If memory is tight: **A**. Gain over C 0.76-4.5x, D 0.27-6.0x. Slower than C in "128 B, one in 3, 60 bits on: ns per start" (compiled for plain x86-64), D in "128 B, one in 3, 60 bits on: ns per start" (compiled for plain x86-64).
- size: 16 KB or more; use: at most one word in 20 can be read at once: **D** (`vectorscan-100`). Gain over A 1.28-18x, B 1.66-35x, C 0.60-3.0x. Slower than C in "262144 B, one word in 200 open, 3 bits on: ns per start" (compiled with AVX-512).
  - If any word may be read before it was written: **A**. Gain over B 0.98-2.1x.
- size: 16 KB or more; use: a third of the words or more can be read at once: **A**. Gain over B 0.88-2.1x, C 2.4-13x, D 2.4-13x. Slower than B in "16384 B, one in 3, 60 bits on: ns per start" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `table-of-functions-mostly-unread` if a large table of addresses is made for each instance.
- Guarded means that something else, such as a bit that is off, keeps the program from reading the word before it is written.
- Not exactly the same result: within the words that are guarded: C and D leave old values in them.
