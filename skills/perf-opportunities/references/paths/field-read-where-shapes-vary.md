# Field read where shapes vary

Problem: Read a field by its name at one place in a program; the list of names belongs to the shape of the object.

Search words: inline cache, hidden class, property lookup, megamorphic

## Versions

- **A**: the names of the shape are searched one by one each time
- **B**: each shape has a small hash table from name to position
- **C** `golang-064`: the place in the program remembers the last shape and the position
- **D** `golang-064`: the place remembers its first four shapes; for all others the names are searched
- **E** `golang-064` + `jemalloc-006`: four shapes at the place, then one table with 1,024 entries for the whole program, then the search
- **F** `harfbuzz-066`: only the one table with 1,024 entries, found by shape and name
- **G** `golang-064` + `sqlite-086` + `jemalloc-006`: four shapes at the place; if all of them gave the same position, it is tried first for other shapes and checked by the name; else the table of E
- **H** `sqlite-086`: the place remembers the last position; it is right if the shape has the wanted name there
- **I**: the same, but the position of the first object is kept for good
- **J** `pcsx2-094`: a table with 16 shapes for each place, found by the number of the shape

## Go straight to

- shape: all objects at the place have the same shape: **C** (`golang-064`). Gain over A 3.0-3.1x, B 1.33-1.49x, D 1.26-1.30x, E 1.36x, F 2.2x, G 1.31-1.33x, H 1.43-1.44x, I 1.48-1.54x, J 1.29-1.32x.
- shape: objects of four or more shapes come to the place: **B**. Gain over A 1.93-6.8x, C 2.2-7.2x, D 1.58-7.7x, E 1.31-3.6x, F 1.51-2.9x, G 1.24-3.7x, H 0.93-8.5x, I 0.96-7.3x, J 1.45-6.6x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.93-6.8x.

## Notes

- A remembered shape is right only if a shape never changes: an object that gets a new field needs another shape.
- The tables of B take several times the memory of the lists of names, once for each shape.
- Shapes had 4 to 24 names here; the search of A is dearer with more.
- The names searched here always exist. If a field can be missing, B must stop at an empty slot, and "missing" must be an answer that C to J can remember too.
- C to J write to what they remember while they read. If several threads run the same place, shape and position must be read and written as one.
