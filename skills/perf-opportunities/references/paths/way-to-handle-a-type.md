# Way to handle a type

Problem: At a place in the program, find out how to handle an object of a type that is known only at run time.

Search words: inline cache, polymorphic, type id, virtual call, vtable

## Versions

- **A**: a search each time: the interfaces of the place are compared with the methods of the type
- **B**: one hash table for the program, asked with type and interface for each interface of the place
- **C**: one hash table for the program, asked with type and place
- **D**: each place keeps the last type and its answer
- **E** `entt-010`: each type gets a small number at its first use; each place has an array with this index. Not if no number can be stored with each type. Takes more memory.
- **F** `golang-064`: each place has a small hash table of its own; 1 of 1,024 misses is noted in it, and more seldom as it grows
- **G** `golang-064`: the same with 1 of 16 misses

## Go straight to

- shape: each place sees one type: **D**. Gain over A 6.9-9.9x, B 20-23x, C 4.2-4.7x, E 1.34-1.41x, F 1.53-2.0x, G 1.53-1.83x.
- shape: each place sees 4 or 40 types: **E** (`entt-010`). Gain over A 12-34x, B 9.7-27x, C 1.83-6.9x, D 10-33x, F 2.1-34x, G 1.61-6.1x.
  - If no number can be stored with each type: **G** (`golang-064`). Gain over A 5.0-19x, B 2.7-14x, C 0.57-3.8x, D 4.2-16x, F 0.99-5.6x. Slower than C in "1000 places, 40 types" (compiled for plain x86-64).
- shape: a place sees 1,000 types: **E** (`entt-010`). Gain over A 26-27x, B 126-132x, C 30-31x, D 27-28x, F 27-28x, G 9.3x.
  - If no number can be stored with each type: **G** (`golang-064`). Gain over A 2.8-2.9x, B 14x, C 3.2-3.4x, D 2.9-3.0x, F 2.9-3.0x.
- Anything else: **G** (`golang-064`), the best over all measured cases without special needs. Gain over A 2.8-19x.

## Notes

- Timed after a long warm-up. F takes the slow way for a long time: with 1,000 places and 40 types it was hardly faster than A.
- The hash tables of B and C stand under a lock for many readers; the threads of a program were not measured, one thread was.
- E: an array is as long as the highest number of a type that the place has seen.
