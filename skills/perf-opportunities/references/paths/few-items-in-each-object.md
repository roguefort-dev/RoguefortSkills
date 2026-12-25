# Few items in each object

Problem: Give each object a list of its own that mostly holds one to a few items.

Search words: small vector, inline storage, small buffer, linked list

## Versions

- **A**: a list for each object: pointer, length and room, with the items in a block of their own
- **B** `abseil-095`: room for one item in the place of the pointer; more items move to a block
- **C** `rocksdb-073`: room for three items inside the object
- **D** `rocksdb-073`: room for seven items inside the object
- **E** `netty-036`: a field for the first item, and a pointer to a list for the others. Not if an item can have any value, so that none is left to say "empty".
- **F**: all items in one pool; an object holds only a number, and marks in two bits of the items say where a list begins and ends. Not if the items need all their bits.
- **G** `duckdb-063`: the items are collected first, then lie in one array, with a second array that says where each object starts. Not if items are added after the first look.

## Go straight to

- size: exactly one item in nearly every object: **E** (`netty-036`). Gain over A 1.44-36x, B 1.10-2.9x, C 1.39-2.7x, D 1.51-4.0x, F 1.04-2.6x, G 1.07-3.8x.
  - If an item can have any value, so that none is left to say "empty": **B** (`abseil-095`). Gain over A 0.53-33x, C 0.67-1.87x, D 0.99-2.8x, F 0.49-2.4x, G 0.66-3.5x. Slower than A in "read 500 objects, one item" (compiled for plain x86-64), C in "read 500 objects, one item" (compiled for plain x86-64), F in "read 500 objects, one item" (compiled for plain x86-64), G in "read 1000000 objects, one item" (compiled with AVX-512).
- size: mostly one to three items, up to about twelve: **D** (`rocksdb-073`). Gain over A 0.86-15x, B 1.05-5.9x, C 0.85-1.45x, E 0.96-10x, F 1.08-2.9x, G 0.90-2.1x. Slower than A in "read 500 objects, mostly 1 to 3 items" (compiled for plain x86-64), C in "build 1000000 objects, mostly 1 to 3 items" (compiled for plain x86-64).
- size: 0 to 40 items: **G** (`duckdb-063`). Gain over A 0.99-2.6x, B 1.00-2.3x, C 1.03-2.0x, D 1.04-1.75x, E 1.16-3.2x, F 1.29-5.2x.
  - If items are added after the first look: **D** (`rocksdb-073`). Gain over A 0.90-1.81x, B 0.91-1.58x, C 0.96-1.40x, E 1.11-2.2x, F 1.24-3.6x.
- Anything else: **C** (`rocksdb-073`), the best over all measured cases without special needs. Gain over A 0.79-24x. Slower than A in "read 500 objects, one item" (compiled for plain x86-64).

## Notes

- See the path `mostly-tiny-sets` if each object owns a set of numbers, and you ask whether a number is in it.
- Room inside is paid for by every object, also an empty one.
- F copies the whole list for each new item, so it is only for short ones.
- In B, test first whether the item is inside and return it at once; reading is then a little faster than with a list, also when everything is in the first cache.
