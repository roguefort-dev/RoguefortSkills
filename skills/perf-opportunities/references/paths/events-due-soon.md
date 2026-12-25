# Events due soon

Problem: Keep events that are due within the next few places of a clock, and fire them when the clock moves on.

Search words: timer wheel, bucket, event queue, ring

## Versions

- **A**: a list sorted by the due place
- **B**: a heap
- **C** `tokio-003`: a ring of slots, each a set of bits for the events; one word marks the filled slots, and the slots are walked. Not if there are thousands of different events, or they have no small numbers.
- **D** `tokio-003`: the same; the next filled slot is found from the word by counting zeros. Not if there are thousands of different events, or they have no small numbers.
- **E** `tokio-003`: a ring of slots with lists of events, and a word for the filled slots
- **F** `netty-015`: a ring of slots with lists of events, walked slot by slot
- **G** `aeron-009`: a word for each event with a bit for each place to come

## Go straight to

- rate: about 10 events for each place: **D** (`tokio-003`). Gain over A 7.0-7.4x, B 4.8-5.2x, C 1.00-1.03x, E 2.3-2.5x, F 2.3-2.4x, G 44-45x.
  - If there are thousands of different events, or they have no small numbers: **F** (`netty-015`). Gain over A 2.9-3.2x, B 2.0-2.3x, E 0.95-1.06x, G 19x.
- rate: one event for each place: **E** (`tokio-003`). Gain over A 2.4-2.6x, B 1.85-1.90x, C 1.02-1.36x, D 0.83-1.16x, F 1.17-1.20x, G 1.41-4.0x. Slower than D in "one for each place, 4 events: ns per trigger" (compiled with AVX-512).
- rate: one event every 8 places: **E** (`tokio-003`). Gain over A 1.62-1.66x, B 1.32-1.37x, C 2.6-2.9x, D 1.60-1.61x, F 2.3-2.4x, G 1.92-2.0x.
- rate: one event every 200 places: **A**. Gain over B 1.20-1.23x, C 8.8-9.6x, D 4.6-4.7x, E 1.71-1.72x, F 11x, G 2.2-2.3x.
- Anything else: **E** (`tokio-003`), the best over all measured cases without special needs. Gain over A 0.58-3.1x. Slower than A in "one every 200 places: ns per trigger" (compiled with AVX-512).

## Notes

- See the path `entries-with-own-lifetimes` if entries can be cancelled, or are due at any time and not only within a few places.
- In C to G no event may be due later than the ring, or the word of G, is long.
- In C to F no event may be due at the present place: it would wait for a whole turn of the ring. Fire it at once.
- An event that is added twice for one place fires once in every version here. Sets of bits cannot do it in another way.
- Not exactly the same result: within the order of events that fire at the same move of the clock.
