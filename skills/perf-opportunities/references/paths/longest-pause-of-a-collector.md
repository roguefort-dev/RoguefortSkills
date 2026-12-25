# Longest pause of a collector

Problem: Free the dead objects of a heap when no free object is left.

Search words: sweep, garbage collector, free list

## Versions

- **A**: mark all living objects, then walk over all objects: clear the marks and link the dead ones
- **B** `luajit-020`: the meaning of the mark changes in each round, so no mark is cleared; the walk still links the dead ones
- **C** `supercollider-076`: marking moves an object to a second linked list; what is left on the first list is joined to the free list in one step
- **D** `luajit-020` + `dotnet-053`: no walk after the marking; the allocation looks for the next dead object itself
- **E** `aeron-033` + `v8-029` + `supercollider-076`: marking in small pieces between allocations, new objects count as living, the lists are joined. Not if no check can be put at each store of a reference.
- **F** `aeron-033` + `v8-029` + `dotnet-053`: marking in small pieces, new objects count as living, the allocation looks for dead ones. Not if no check can be put at each store of a reference.

## Go straight to

- use: the longest pause counts: **F** (`aeron-033` + `v8-029` + `dotnet-053`). Gain over A 54-1934x, B 53-1922x, C 33-2199x, D 25-1408x, E 1.15-1.36x.
  - If no check can be put at each store of a reference: **D** (`luajit-020` + `dotnet-053`). Gain over A 1.37-2.1x, B 1.35-2.1x, C 1.31-1.72x.
- use: the time of the whole program counts: **A**. Gain over B 0.99-1.01x, C 0.94-1.18x, D 1.05-1.08x, E 1.25-1.48x, F 1.23-1.48x.
- Anything else: **D** (`luajit-020` + `dotnet-053`), the best over all measured cases without special needs. Gain over A 0.92-2.1x.

## Notes

- See the path `dead-objects-swept-into-free-lists` if the marks are done and only the walk that makes dead objects free is to be faster.
- See the path `room-found-by-cleaning-pages` if the marking has ended, and it is open which page to clean first.
- Marking in pieces needs spare objects for the time in which it runs, else the program waits for the end of the marking.
- Let the search of the allocation go round the heap and go on where it stood when a marking ends. From the start of the heap it would first pass over everything that was allocated during the marking, and all of that is alive.
- C and E need two links in each object, because marking takes it out of the middle of a list.
- Not exactly the same result: within which free place is used next, and when a dead object is noticed.
