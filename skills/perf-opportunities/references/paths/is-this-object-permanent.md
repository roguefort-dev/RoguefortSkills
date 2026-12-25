# Is this object permanent

Problem: Tell for each reference whether its object is one of the permanent ones, which never move and never die.

Search words: immortal, garbage collector, address range, tag bit

## Versions

- **A**: the flag in the header of the page that holds the object
- **B** `v8-152`: all permanent objects lie at the start of the heap; the reference is compared with the end of that range. Not if permanent objects can lie anywhere in the heap.
- **C** `nginx-039`: the lowest bit of each reference says it. Needs a storage order of its own.
- **D** `sqlite-061`: one bit for each page number, in a table of its own
- **E**: a flag in the header of the object
- **F**: the flags of the page are read once, for this question and for the next one

## Go straight to

- use: only this question is asked: **C** (`nginx-039`). Gain over A 6.5-81x, B 0.97-1.35x, D 4.0-11x, E 6.4-99x.
  - If the storage order is given: **B** (`v8-152`). Gain over A 4.8-83x, D 2.9-11x, E 4.7-101x.
    - If permanent objects can lie anywhere in the heap: **D** (`sqlite-061`). Gain over A 1.63-7.7x, E 1.61-9.2x.
- use: other flags of the page are read right after, for the objects that are not permanent: **B** (`v8-152`). Gain over C 0.96-1.09x, D 1.04-1.41x, F 0.98-1.40x.
  - If permanent objects can lie anywhere in the heap: **C** (`nginx-039`). Gain over D 1.02-1.31x, F 0.97-1.35x.
    - If the storage order is given: **F**. Gain over D 0.96-1.09x.
- Anything else: **D** (`sqlite-061`), the best over all measured cases without special needs. Gain over A 1.63-7.7x.

## Notes

- See the path `is-it-one-known-object` if the question is about one certain object.
- C needs aligned objects, and every reader of a reference must clear the bit.
