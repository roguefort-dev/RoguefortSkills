# Notes that start and end at any time

Problem: Get memory for the state of a note when it starts and give it back when the note ends, in a synthesiser that must never be late.

Search words: voice, real-time, preallocate

## Versions

- **A**: the allocator is asked for each note
- **B** `pebble-070`: one spare state is kept for each instrument, the rest goes back to the allocator
- **C** `nginx-051`: all states of an instrument are made before the start and lie in a free list. Not if the highest number of notes of an instrument is not known.
- **D** `flycast-137`: every ended state goes into a list of its instrument; the allocator is asked only when the list is empty
- **E** `folly-085`: the same, but new states are made in blocks of 32

## Go straight to

- use: the mean time counts: **E** (`folly-085`). Gain over A 3.2-3.5x, B 2.7-2.8x, C 0.96-1.00x, D 1.03-1.10x.
- use: the slowest block of sound counts, once the pools have grown: **E** (`folly-085`). Gain over A 3.3-15x, B 4.0-18x, C 0.98-1.02x, D 1.01-1.07x.
- use: memory counts (fewest bytes): **A**. Gain over B 1.00x, C 1.12-1.21x, D 1.12-1.21x, E 1.88-3.6x.
- use: the slowest block of sound counts, from the first note on: **C** (`nginx-051`). Gain over A 31-36x, B 31-44x, D 33-43x, E 36-56x.
  - If the highest number of notes of an instrument is not known: **A**. Gain over B 0.98-1.21x, D 1.08-1.32x, E 1.12-1.73x.
- Anything else: **D** (`flycast-137`), the best over all measured cases without special needs. Gain over A 0.76-14x. Slower than A in "about 700 notes, worst block of the first second" (compiled with AVX-512).

## Notes

- D and E never give memory back. While they grow, a block takes as long as with the allocator, or longer.
- C must have an answer for one note too many, such as ending the oldest one.
- In B to E a state comes back with its old contents. Write every field at the start of a note.
- Write once to all memory of C before the start, or the first notes wait for the system to hand out its pages.
