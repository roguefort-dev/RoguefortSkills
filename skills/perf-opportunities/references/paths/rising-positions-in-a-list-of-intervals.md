# Rising positions in a list of intervals

Problem: Say for many positions, which mostly rise, whether an interval of a sorted list covers them.

Search words: cursor, galloping

## Versions

- **A**: the list is read from its beginning for each position
- **B** `dolphin-210`: a binary search over the whole list for each position
- **C**: a cursor moves forward; if no interval covers the position, it stays where it was
- **D** `haproxy-003`: the cursor moves past all intervals that end before the position, also if none covers it; if a position goes back, the cursor is set anew by a binary search
- **E** `haproxy-003` + `v8-036`: the same, but a position that goes back is answered by a search in the part already passed, and the cursor stays
- **F** `simdjson-012`: the cursor as in D; if a position goes back, it starts again at the beginning
- **G** `sqlite-015`: the cursor moves a few steps, about the logarithm of the length; then the rest is searched by halves
- **H** `croaring-003` + `v8-036`: the cursor moves in steps that double, then a binary search in the last step; positions that go back as in E
- **I** `haproxy-013` + `haproxy-003`: intervals that touch are joined once; then the cursor of D runs over the shorter list. Not if the answer must say which interval it is.
- **J** `haproxy-013` + `dolphin-210`: intervals that touch are joined once; then a binary search for each position. Not if the answer must say which interval it is.

## Go straight to

- size: a dozen intervals; order: rising, or a few positions go back: **B** (`dolphin-210`). Gain over A 1.36-1.49x, C 1.32-1.79x, D 0.94-1.09x, E 0.96-1.07x, F 1.11-1.38x, G 1.02-1.13x, H 1.09-1.24x, I 0.95-1.12x, J 0.98-1.13x.
- size: 1,000 intervals or more; order: rising, several positions for each interval: **D** (`haproxy-003`). Gain over A 49-52x, B 2.8-5.5x, C 1.67-1.88x, E 0.97-1.02x, F 1.22-1.34x, G 1.03-1.15x, H 1.14-1.19x, I 0.99-1.12x, J 2.7-5.6x.
- size: 1,000 intervals or more; order: rising, but 1 position in 20 goes back: **E** (`haproxy-003` + `v8-036`). Gain over A 44-50x, B 2.5-4.6x, C 3.2-126x, D 1.41-14x, F 2.6-3.5x, G 1.32-1.80x, H 1.13-1.18x, I 1.38-13x, J 2.5-4.6x.
- size: 1,000 intervals; order: rising, one position for 50 intervals: **B** (`dolphin-210`). Gain over A 12-13x, C 6.0-6.4x, D 1.91-1.97x, E 1.98x, F 2.1-3.0x, G 2.5-2.6x, H 2.2-2.3x, I 1.96-1.99x, J 0.99-1.00x.
- size: 100,000 intervals; order: rising, one position for 50 intervals: **D** (`haproxy-003`). Gain over A 628-660x, B 1.11-1.17x, C 3.5-3.8x, E 1.00x, F 1.07-1.60x, G 3.2-3.3x, H 1.27x, I 1.00x, J 1.12-1.28x.
- shape: most intervals touch the next one: **I** (`haproxy-013` + `haproxy-003`). Gain over A 2.8-107x, B 1.80-11x, C 2.0-3.0x, D 1.84-2.5x, E 1.78-2.6x, F 2.1-3.0x, G 1.83-2.9x, H 1.76-2.9x, J 0.81-8.8x. Slower than J in "12 intervals, 4 for each, 9 in 10 intervals touch" (compiled for plain x86-64).
  - If the answer must say which interval it is: **D** (`haproxy-003`). Gain over A 1.45-58x, B 0.94-5.5x, C 1.05-1.32x, E 0.96-1.04x, F 1.08-1.25x, G 0.95-1.12x, H 0.96-1.14x.
- order: all positions lie close together, behind many intervals: **H** (`croaring-003` + `v8-036`). Gain over A 2.0-127x, B 2.8-15x, C 2.8-255x, D 1.24-7.2x, E 1.24-7.2x, F 1.93-14x, G 1.47-1.49x, I 1.24-7.3x, J 2.8-15x.
- Anything else: **H** (`croaring-003` + `v8-036`), the best over all measured cases without special needs. Gain over A 1.20-520x.

## Notes

- The list is sorted, and its intervals do not overlap.
- Joining was not timed. It pays only if the list is used often and does not change in between.
- With 100,000 intervals some versions were left out because they were far too slow: A everywhere but with one position for 50 intervals, C if all positions lie behind many intervals, F if positions go back.
