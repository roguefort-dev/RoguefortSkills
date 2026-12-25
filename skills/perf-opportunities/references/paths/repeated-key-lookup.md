# Repeated key lookup

Problem: Look up many keys in a sorted table, where a key is often equal or close to the one before.

Search words: finger search, galloping

## Versions

- **A**: a binary search for each key
- **B** `haproxy-080`: the last key and its place are kept, and compared first
- **C** `haproxy-080`: the entry at the last place is compared, then the one behind it, then a search follows
- **D** `croaring-003`: steps that double from the last place, then a binary search in the last step; a smaller key starts from the front
- **E** `sqlite-086`: 16 places chosen by a hash of the key hold the keys found last
- **F** `envoy-091`: the four keys found last, the newest in front

## Go straight to

- order: each key about a hundred times in a row: **B** (`haproxy-080`). Gain over A 9.9-17x, C 0.99-1.11x, D 3.3-5.3x, E 1.23-1.68x, F 1.22-1.98x.
- order: each key one to three times in a row: **B** (`haproxy-080`). Gain over A 1.36-1.68x, C 1.25-2.3x, D 2.8-5.2x, E 1.10-1.52x, F 1.37-2.5x.
- order: the same four keys in turn: **E** (`sqlite-086`). Gain over A 3.6-8.8x, B 3.8-8.8x, C 4.4-9.2x, D 11-16x, F 1.29-3.9x.
- order: runs of neighbours: **C** (`haproxy-080`). Gain over A 5.6-8.0x, B 5.8-8.3x, D 3.9-5.8x, E 6.4-8.8x, F 9.9-10x.
- order: random: **A**. Gain over B 1.01-1.10x, C 1.03-1.22x, D 2.7-4.6x, E 1.04-1.55x, F 1.17-1.81x.
- order: ascending; size: 1,000 keys in the table, far fewer than questions: **C** (`haproxy-080`). Gain over A 11x, B 1.15-1.28x, D 5.2x, E 1.95-2.0x, F 2.2-2.3x.
- order: ascending; size: 65,536 keys in the table or more, at least as many as questions: **D** (`croaring-003`). Gain over A 1.63-2.0x, B 1.23-2.1x, C 1.50-2.1x, E 1.44-2.0x, F 2.1-2.5x.
- Anything else: **C** (`haproxy-080`), the best over all measured cases without special needs. Gain over A 0.63-16x. Slower than A in "1,000 keys in the table, asked for: runs of 1 to 3" (compiled with AVX-512).

## Notes

- See the path `rising-keys-in-a-sorted-list` if the keys always rise.
- See the path `cubic-curve-read-at-a-moving-place` if the place is on a smooth curve through points.
- All keys were in the table here. If one can be missing, C has to test that its place lies inside the table before it reads there, since a key above the largest one leaves the place behind the end.
- A change of the table makes the kept places wrong: forget them then.
