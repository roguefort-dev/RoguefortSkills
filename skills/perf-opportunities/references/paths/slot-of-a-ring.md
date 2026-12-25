# Slot of a ring

Problem: Put items into a ring and take them out again, one thread, with a size that is known only at run time.

Search words: power of two, wrap, conditional subtract

## Versions

- **A**: two places that go back to 0 with a remainder, and a count of the items; no bounds check in front of it
- **B** `ffmpeg-116`: the same with a comparison in place of the remainder
- **C** `pcsx2-052`: two positions that only grow; a mask kept in a field gives the slot. Not if the number of slots cannot be a power of two.
- **D** `pcsx2-052` + `pebble-103`: the same, but the mask is made from the length of the array where it is used, so the compiler can leave out the bounds check. Not if the number of slots cannot be a power of two.
- **E** `ffmpeg-297` + `pcsx2-052`: the mask in a field and access to the memory without a bounds check. Not if the number of slots cannot be a power of two. Goes wrong for some inputs.
- **F** `duckstation-162` + `ffmpeg-116`: many items at once: one copy up to the end of the array and one from its start

## Go straight to

- use: one item after the other goes in and out: **D** (`pcsx2-052` + `pebble-103`). Gain over A 2.7-3.4x, B 1.25-1.54x, C 1.18-1.47x, E 1.00x.
  - If the number of slots cannot be a power of two: **B** (`ffmpeg-116`). Gain over A 2.2-2.6x.
- use: about 100 items at once go in or out: **F** (`duckstation-162` + `ffmpeg-116`). Gain over A 12-16x, B 5.9-6.3x, C 5.0-5.4x, D 4.8-5.3x, E 4.8-5.5x.
- Anything else: **B** (`ffmpeg-116`), the best over all measured cases without special needs. Gain over A 1.90-2.7x.

## Notes

- See the path `ring-beside-words-of-another-thread` if another thread writes to memory right beside the slots.
- With a bounds check in front of the remainder A ran as fast as B in earlier runs, probably because the compiler then knew that the place lies inside and left out the division. Write B, which does not depend on that.
- Test the length once at the start, so that it is a power of two and not zero; D gives wrong slots otherwise.
- Measured with items of 8 bytes, in rings of 1,024 and 4 million slots.
