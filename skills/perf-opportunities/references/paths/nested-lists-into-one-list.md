# Nested lists into one list

Problem: Turn nested lists of numbers into one flat list.

Search words: flatten, recursion, extend, comprehension

## Versions

- **A**: a function that returns a new list for each level and joins the lists of the levels below
- **B**: a list for each level, appended to the one above at its end
- **C** `duckdb-084`: one result list is passed down, each level appends to it; it grows as needed
- **D** `duckdb-084`: a first walk counts, the result gets its final size, a second walk fills it
- **E** `duckdb-084`: the same, and the second walk does not test for room
- **F** `capnp-013`: a list of all pieces and their total length first, then one copy
- **G** `bevy-110`: no recursion: one stack holds the open lists of all levels

## Go straight to

- size: about 30 numbers: **E** (`duckdb-084`). Gain over A 4.6-19x, B 3.7-15x, C 1.60-3.2x, D 1.03-1.16x, F 1.39-2.4x, G 3.2-4.0x.
- size: thousands of numbers or more: **C** (`duckdb-084`). Gain over A 11-35x, B 3.0-31x, D 0.80-1.52x, E 0.79-1.49x, F 0.80-1.60x, G 0.95-1.43x. Slower than D in "few lists, about 300000 numbers" (compiled for plain x86-64), E in "few lists, about 300000 numbers" (compiled with AVX-512), F in "few lists, about 300000 numbers" (compiled with AVX-512).
- Anything else: **E** (`duckdb-084`), the best over all measured cases without special needs. Gain over A 4.6-29x.

## Notes

- See the path `sum-over-a-tree-that-may-be-deep` if the tree is only walked and can be very deep.
- A to F call themselves for each level, so very deep lists can overflow the call stack; G cannot.
