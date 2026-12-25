# Overlaps in a list of slots

Problem: Test that no two slots of a list overlap.

Search words: interval, validation, sweep

## Versions

- **A**: each slot is compared with all earlier ones, and the loop ends at the first overlap
- **B**: the same, but the inner loop always runs to its end, so that several slots can be compared at once
- **C**: each slot is compared with the first ones, and then with others at steps that double. Not exact.
- **D** `kafka-011`: a copy of the list is sorted by address, and each slot is compared with the next one
- **E** `kafka-011` + `pebble-006`: the slots go one by one into an ordered map, and each is compared with its two neighbours there
- **F**: each slot is compared with the one before and with 8 others at random. Not exact.

## Go straight to

- size: about 20 slots: **D** (`kafka-011`). Gain over A 1.37-2.2x, B 1.31-1.94x, C 2.3-3.1x, E 3.0-10x, F 2.2-3.5x.
- size: 300 slots or more: **D** (`kafka-011`). Gain over A 13-714x, B 9.3-1168x, C 1.86-20x, E 7.8-78x, F 1.81-8.3x.
- Anything else: **D** (`kafka-011`), the best over all measured cases without special needs. Gain over A 1.37-714x.

## Notes

- C missed most mistakes in lists of hundreds of slots and nearly all in lists of thousands. F found those between neighbours in the list, but few others. The rest find every overlap.
- E can say at once which new slot is wrong while the list grows.
- The times are those of lists without an overlap. If one stands near the front, A, B, C, E and F end early.
- Leave empty slots out first: E can take one at the start of another slot for an overlap, which the others do not.
