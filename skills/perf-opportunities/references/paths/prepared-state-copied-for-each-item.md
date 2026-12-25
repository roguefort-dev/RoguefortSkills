# Prepared state copied for each item

Problem: Each item of 64 bytes or 2 KB needs the prepared state of its session, a key table and a start value; two threads cannot use one state at a time.

Search words: cipher context, clone, hmac, thread-local, refcount

## Versions

- **A**: a copy of the whole state on the heap for each item, freed after it
- **B** `nginx-054`: a copy of the whole state on the stack for each item
- **C** `haproxy-067`: table and start value are copied into a place that the thread keeps; what all sessions share is borrowed and not counted
- **D** `netty-077`: each thread keeps a copy for each session and sets only the changing part back. Takes more memory.
- **E** `zstd-051`: all threads read the one key table; only the changing part, 32 bytes, is on the stack. Not if the library does not take the key table and the changing part separately.

## Go straight to

- size: items of about 64 bytes; threads: 1: **E** (`zstd-051`). Gain over A 4.8-5.5x, B 1.59-1.69x, C 1.12-1.25x, D 0.97-1.27x.
  - If the library does not take the key table and the changing part separately:
    - Compiled for plain x86-64: **D** (`netty-077`). Gain over A 4.2-5.7x, B 1.35-1.74x, C 1.03-1.29x.
      - If memory is tight: **C** (`haproxy-067`). Gain over A 4.1-4.4x, B 1.31-1.35x.
    - Compiled with AVX-512 allowed: **C** (`haproxy-067`). Gain over A 4.2-4.8x, B 1.40-1.45x, D 0.90-1.11x. Slower than D in "items of 64 bytes, one session, 1 thread" (compiled with AVX-512).
- size: items of about 64 bytes; threads: 4: **E** (`zstd-051`). Gain over A 17-24x, B 13-19x, C 1.12-1.55x, D 0.95-1.24x.
  - If the library does not take the key table and the changing part separately: **D** (`netty-077`). Gain over A 15-24x, B 11-20x, C 0.92-1.38x.
    - If memory is tight: **C** (`haproxy-067`). Gain over A 11-22x, B 8.3-16x.
- size: items of about 2 KB: **C** (`haproxy-067`). Gain over A 1.12-1.24x, B 1.00-1.03x, D 0.96-1.01x, E 0.94-1.02x.
- Anything else: **C** (`haproxy-067`), the best over all measured cases without special needs. Gain over A 1.12-22x.

## Notes

- See the path `state-made-for-each-message` if a message comes in several parts and its state must live between them.
- A and B copy a counted reference that all sessions share: with several threads this counter is what costs the time, not the copy.
- The copies of D were made before the clock started. They must be made anew or thrown away when a session gets a new key or ends.
- The table had 256 bytes. Clear copies of secret keys after use: that costs time in A, B and C which is not in the figures.
- In C and E the session and what it shares must stay until the item is done, since no reference is counted. In E nobody may change the key table meanwhile.
