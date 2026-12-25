# Calls through an interface

Problem: Call a method of an interface on objects of different classes, where each class has a list of its interfaces.

Search words: interface dispatch, vtable, itable, inline cache

## Versions

- **A**: the list of the class is searched for the interface at each call
- **B** `jemalloc-006`: a small table, indexed by class and method, remembers the targets found
- **C** `haproxy-094` + `jemalloc-006`: the class is compared with the most frequent one, whose method stands in line; other classes go through the table
- **D**: each place of a call remembers the class it met last and its target; another class is searched and replaces it
- **E** `mgba-010`: the objects are grouped by class first, then one search for each group. Not if the calls must keep their order.

## Go straight to

- shape: one class at this place: **D**. Gain over A 2.3-5.4x, B 2.1x, C 0.97-0.98x, E 2.3-2.5x.
- shape: two classes, one of them for about 95 of 100 objects: **C** (`haproxy-094` + `jemalloc-006`). Gain over A 2.4-3.7x, B 1.88-2.1x, D 1.30-1.40x, E 2.7-2.8x.
- shape: 6 to 60 classes, some more frequent: **E** (`mgba-010`). Gain over A 1.89-4.2x, B 1.14-1.52x, C 1.28-1.79x, D 1.81-3.9x.
  - If the calls must keep their order: **B** (`jemalloc-006`). Gain over A 1.32-3.4x, C 1.04-1.18x, D 1.26-3.3x.
- shape: thousands of classes, all as frequent; size: 1 to 3 interfaces for each class: **A**. Gain over B 1.02-1.06x, C 1.09-1.13x, D 0.97-1.00x, E 0.97-0.99x.
- shape: thousands of classes, all as frequent; size: 10 or more interfaces for each class: **E** (`mgba-010`). Gain over A 1.39-1.42x, B 1.15-1.21x, C 1.21-1.27x, D 1.39-1.41x.
  - If the calls must keep their order: **B** (`jemalloc-006`). Gain over A 1.18-1.21x, C 1.05x, D 1.17-1.21x.
- Anything else: **C** (`haproxy-094` + `jemalloc-006`), the best over all measured cases without special needs. Gain over A 0.88-5.5x. Slower than A in "2,000 classes, 1 to 3 interfaces each" (compiled for plain x86-64).

## Notes

- B, C and D must forget their entries if a class can be changed or unloaded.
- With several threads class and target of an entry must be read and written as one, or each thread has a table of its own.
- C needs to know the usual class, from a profile or from the first calls.
- With a few short lists of interfaces and many classes, keep no table (`sqlite-089`).
- Not exactly the same result: within the order of the calls: E calls class by class.
