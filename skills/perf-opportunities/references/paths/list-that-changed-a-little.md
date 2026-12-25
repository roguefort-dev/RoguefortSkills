# List that changed a little

Problem: Put a list in order again that was sorted and has changed a little, such as the places where the edges of a shape cross one picture line after the other.

Search words: nearly sorted, bubble sort, insertion sort

## Versions

- **A**: passes that exchange neighbours, each one item shorter than the last, until a pass finds nothing
- **B**: the same without a branch; the item that is carried along stays in a register
- **C**: passes that exchange neighbours, each only up to the last exchange of the one before
- **D**: the same without a branch; the item that is carried along stays in a register
- **E** `dav1d-004`: insertion sort
- **F** `dav1d-004`: insertion sort that keeps the largest item so far in a register, so that an item in its place costs one comparison
- **G**: the stable sort of the library
- **H** `duckdb-004`: the unstable sort of the library. Not if equal items must keep their order.

## Go straight to

- order: in most calls nothing has changed: **H** (`duckdb-004`). Gain over A 1.04-1.74x, B 1.23-2.5x, C 1.00-1.73x, D 1.14-2.5x, E 1.23-1.95x, F 1.21-2.5x, G 0.95-1.30x.
  - If equal items must keep their order: **G**. Gain over A 1.00-1.55x, B 1.16-2.2x, C 0.97-1.54x, D 1.07-2.2x, E 1.16-1.55x, F 1.19-2.2x.
- size: about 8 items; order: one or two items have moved:
  - Compiled for plain x86-64: **H** (`duckdb-004`). Gain over A 1.43-2.4x, B 1.65-2.5x, C 1.39-2.3x, D 1.31-2.4x, E 1.09-1.25x, F 1.17-1.26x, G 1.08-1.19x.
    - If equal items must keep their order: **G**. Gain over A 1.26-2.2x, B 1.38-2.3x, C 1.16-2.1x, D 1.10-2.2x, E 0.99-1.05x, F 0.98-1.11x.
  - Compiled with AVX-512 allowed: **G**. Gain over A 1.44-2.1x, B 1.76-2.8x, C 1.14-2.1x, D 1.29-2.6x, E 1.14-1.17x, F 1.06-1.11x, H 0.86-1.05x. Slower than H in "8 items, one small item at the end" (compiled with AVX-512).
- size: 64 items or more; order: a tenth of the items moved by a few places: **F** (`dav1d-004`). Gain over A 3.3-7.0x, B 2.2-7.6x, C 3.0-6.3x, D 2.3-6.8x, E 1.20-1.74x, G 3.2-10x, H 2.3-7.4x.
- size: 64 items or more; order: one pair of neighbours exchanged:
  - Compiled for plain x86-64: **E** (`dav1d-004`). Gain over A 1.36-1.84x, B 1.30-1.87x, C 1.08-1.47x, D 1.21-2.1x, F 1.00-1.41x, G 1.64-2.3x, H 3.2-8.7x.
  - Compiled with AVX-512 allowed: **F** (`dav1d-004`). Gain over A 1.89-1.94x, B 2.3-2.7x, C 1.51-1.53x, D 1.81-2.2x, E 1.03-1.68x, G 1.63-3.4x, H 4.6-8.9x.
- size: 64 items or more; order: one small item came to the end: **E** (`dav1d-004`). Gain over A 10-243x, B 16-471x, C 15-243x, D 16-465x, F 0.85-1.59x, G 2.0-2.8x, H 2.8-6.6x. Slower than F in "64 items, one small item at the end" (compiled with AVX-512).
- Anything else: **F** (`dav1d-004`), the best over all measured cases without special needs. Gain over A 0.68-215x. Slower than A in "64 items, still in order" (compiled for plain x86-64).

## Notes

- See the path `sort-few-small-items` if up to 8 items come in any order.
- See the path `sort-partly-ordered` if a long column has to be sorted once and may already be partly in order.
- See the path `rows-slightly-out-of-order` if new rows arrive in batches and some are late.
- See the path `sort-keys-in-a-small-range` if the list is long and its keys are whole numbers that lie close together.
- If the list can also come in any order, take the sort of the library: the time of A to F grows with the square of the length then.
- The items were whole numbers of 64 bits, with a cheap comparison. All times hold one copy of the list.
