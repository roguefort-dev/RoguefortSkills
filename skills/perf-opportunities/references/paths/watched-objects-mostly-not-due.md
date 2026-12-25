# Watched objects mostly not due

Problem: In each pass open those of many objects whose time for the next check has come.

Search words: polling, time slicing, stagger, backoff, bucket

## Versions

- **A**: the time of the last check and the interval are fields of the object; the pass opens every object to compare them
- **B** `varnish-038`: both numbers lie in two arrays; the pass compares there and opens only the due ones
- **C** `varnish-038`: one array with the time of the next check
- **D** `varnish-038`: the same array; one question for 16 entries, and only if one of them is due, a test for each
- **E** `aeron-009`: a heap, ordered by the time of the next check. Not if the due objects must be opened in the order of the list.
- **F** `h2o-006`: a wheel of 256 slots of time; an object that comes up a round too early goes back into its slot. Not if the due objects must be opened in the order of the list.

## Go straight to

- hits: hardly any object is due in a pass: **E** (`aeron-009`). Gain over A 43-127x, B 17-56x, C 17-66x, D 5.4-41x, F 0.94-5.1x.
  - If the due objects must be opened in the order of the list: **D** (`varnish-038`). Gain over A 1.57-23x, B 1.27-3.6x, C 1.36-4.6x.
- hits: 1 in 100 is due: **F** (`h2o-006`). Gain over A 3.5-10x, B 3.2-6.1x, C 3.3-6.9x, D 2.4-6.4x, E 2.0-5.5x.
  - If the due objects must be opened in the order of the list: **D** (`varnish-038`). Gain over A 0.97-3.3x, B 0.88-1.53x, C 0.92-1.77x. Slower than B in "200 objects, 1 in 100 due" (compiled for plain x86-64).
- hits: 30 in 100 are due; size: 200 objects: **A**. Gain over B 0.96-1.03x, C 1.07-1.09x, D 1.22-1.40x, E 8.6-9.0x, F 1.94-1.95x.
- hits: 30 in 100 are due; size: 2,000 objects: **F** (`h2o-006`). Gain over A 1.84-2.0x, B 1.64-1.65x, C 1.69-1.90x, D 1.94-2.2x, E 8.1-8.2x.
  - If the due objects must be opened in the order of the list: **B** (`varnish-038`). Gain over A 1.12-1.23x, C 1.02-1.16x, D 1.17-1.32x.
- hits: 30 in 100 are due; size: 100,000 objects: **C** (`varnish-038`). Gain over A 1.65-1.73x, B 1.03-1.06x, D 1.13-1.28x, E 6.9-7.3x, F 1.12-1.16x.
- Anything else: **D** (`varnish-038`), the best over all measured cases without special needs. Gain over A 0.72-23x. Slower than A in "200 objects, 30 in 100 due" (compiled for plain x86-64).

## Notes

- See the path `connection-timeouts` if activity moves the deadlines again and again.
- See the path `take-expired-fields` if every item must be taken in exactly its millisecond.
- See the path `timeouts-by-coarse-ticks` if a coarse tick is enough and the timeouts fit into one byte.
- Objects of 240 bytes, each allocated on its own; intervals between 1 and 8 units.
- With hardly any due and 100,000 objects the heap and the wheel are equal within 1.2 times; with fewer objects the heap was 2.6 to 5.2 times as fast as the wheel.
- Whoever changes an interval must also change the array, the heap or the slot.
