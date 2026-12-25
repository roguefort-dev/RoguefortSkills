# Region from sorted pieces

Problem: Add many pieces [start, end) to a region that is kept as a sorted list without overlaps.

Search words: interval, dirty rectangle

## Versions

- **A**: each piece is merged into the region by a pass over both lists
- **B**: the pieces are halved again and again, and the two regions are merged
- **C** `kafka-011`: the pieces are sorted by their start, then one pass joins neighbours
- **D** `skia-007`: the pieces are written straight to the end of the result; a piece that touches the last one makes it longer. Not if pieces can overlap or come in another order.
- **E** `skia-007` + `kafka-011`: one pass tests the order; if it is right the pieces are joined in one pass, else they are sorted first
- **F** `sqlite-005` + `nginx-061`: each piece is compared with the last one of the result; only if it belongs before it, its place is searched and it is put in

## Go straight to

- order: sorted, without overlaps: **E** (`skia-007` + `kafka-011`). Gain over A 2.7-477x, B 4.3-27x, C 1.13-1.51x, D 0.93-0.99x, F 0.98-1.08x.
- order: nearly sorted, a single piece or about 1 in 50 at a wrong place; size: up to about 100 pieces: **F** (`sqlite-005` + `nginx-061`). Gain over A 2.2-10x, B 3.5-7.2x, C 1.27-1.28x, E 1.28-1.30x.
- order: nearly sorted, about 1 piece in 50 at a wrong place; size: thousands of pieces: **C** (`kafka-011`). Gain over A 80-83x, B 5.3-5.4x, E 0.99x, F 1.70-1.74x.
- order: any; size: a handful of pieces: **F** (`sqlite-005` + `nginx-061`). Gain over A 2.2x, B 3.3x, C 1.20-1.23x, E 1.23-1.24x.
- order: any; size: 100 pieces or more: **C** (`kafka-011`). Gain over A 5.5-69x, B 5.0-7.1x, E 0.99-1.00x, F 1.45-3.5x.
- Anything else: **C** (`kafka-011`), the best over all measured cases without special needs. Gain over A 1.72-396x.

## Notes

- Leave out empty pieces first.
- F moves the rest of the list for each piece in the middle, so its time grows with the square of the number when the order is random.
- The region was empty at first. If it holds a long list already, join the new pieces among themselves, then merge the two lists once.
