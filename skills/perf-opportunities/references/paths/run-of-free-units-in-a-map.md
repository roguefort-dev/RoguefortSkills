# Run of free units in a map

Problem: Find the lowest place with n free units in a row in a bitmap, take it, and give runs back, again and again.

Search words: page allocator, allocator, bit trick, free pages

## Versions

- **A**: bit by bit, with a counter for the free units in a row
- **B** `mimalloc-004`: the window of n bits is tested from its end; if a unit is used, the search goes on behind it
- **C** `golang-002` + `rocksdb-131`: word by word: a word gets the length of the free run at the end of the one before, and a run inside a word is found by shifting it onto itself
- **D** `jemalloc-002` + `golang-002`: the same, and a second bitmap says which words have a free unit at all
- **E** `golang-001` + `golang-002`: each 512 units have three numbers (free at the start, longest free run, free at the end); the search goes along these numbers
- **F** `golang-001` + `golang-002`: the same with a tree: each eight entries are joined to one on the level above

## Go straight to

- size: tens of thousands of units; rate: half of them used: **C** (`golang-002` + `rocksdb-131`). Gain over A 7.5-7.9x, B 2.4x, D 1.19-1.20x, E 1.53-1.59x, F 1.76-1.84x.
- size: tens of thousands of units; rate: nine in ten used: **E** (`golang-001` + `golang-002`). Gain over A 17-41x, B 3.4-4.9x, C 1.53-1.91x, D 1.93-2.5x, F 1.04-1.18x.
- size: millions of units: **F** (`golang-001` + `golang-002`). Gain over A 286-1139x, B 42-204x, C 13-81x, D 18-70x, E 1.38-3.2x.
- Anything else: **F** (`golang-001` + `golang-002`), the best over all measured cases without special needs. Gain over A 4.3-1139x.

## Notes

- See the path `longest-stretch-in-a-bit-mask` to find the longest run in one word or a small mask.
- See the path `free-place-for-several-registers` if the map is a few words.
- See the path `allocate-block-number` if single units are taken.
- See the path `run-of-pages-in-a-free-list` if the free units are kept as sorted lists of numbers.
- See the path `run-of-numbers-in-a-sorted-list` if the free units are one sorted list of numbers.
- The numbers of E and F were brought up to date at each change, and that is part of the time.
- The map had been in use for long: its front is full, and free runs lie far behind. In a fresh map every version finds a place at once.
- The time also holds the taking and giving back. Several threads need a lock around all of it.
- Measured with runs of 1 to 440 units.
