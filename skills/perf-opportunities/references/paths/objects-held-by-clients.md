# Objects held by clients

Problem: Keep track of which clients hold which objects, and give back everything that a client holds when it leaves.

Search words: lease, reverse index, linked list, invalidation

## Versions

- **A**: each object has a hash set of its clients; when a client leaves, all objects are asked
- **B**: each object has a short list of its clients; when a client leaves, all objects are asked
- **C** `arrow-036`: each client has a hash set of its objects, and each object only counts its clients. Not if the program often asks which clients hold an object.
- **D** `dolphin-261`: both sides have a hash set
- **E** `duckdb-101`: each client has one bit for each object, and each object counts its clients. Takes more memory. Not if the program often asks which clients hold an object.

## Go straight to

- use: objects are taken and given back: **E** (`duckdb-101`). Gain over A 3.1-8.1x, B 1.19-12x, C 4.3-8.1x, D 7.2-12x.
  - If memory is tight: **B**. Gain over A 0.54-4.7x, C 0.52-6.0x, D 1.02-6.9x. Slower than A in "1000 objects, 64 clients with 300 each, give back and take" (compiled for plain x86-64), C in "1000 objects, 64 clients with 300 each, give back and take" (compiled for plain x86-64).
- use: a client leaves; size: about 1,000 objects: **E** (`duckdb-101`). Gain over A 9.9-65x, B 3.6-31x, C 3.1-4.4x, D 5.0-12x.
  - If memory is tight: **C** (`arrow-036`). Gain over A 3.2-18x, B 1.18-8.5x, D 1.46-2.8x.
    - If the program often asks which clients hold an object: **D** (`dolphin-261`). Gain over A 1.17-12x, B 0.47-5.2x. Slower than B in "1000 objects, 4 clients with 300 each, leave and come back" (compiled with AVX-512).
- use: a client leaves; size: about 100,000 objects: **C** (`arrow-036`). Gain over A 75-1566x, B 18-252x, D 1.33-3.2x, E 0.63-4.3x. Slower than E in "100000 objects, 4 clients with 300 each, leave and come back" (compiled with AVX-512).
  - If the program often asks which clients hold an object: **D** (`dolphin-261`). Gain over A 30-1175x, B 5.8-169x.
- Anything else: **D** (`dolphin-261`), the best over all measured cases without special needs. Gain over A 0.34-1175x. Slower than A in "100000 objects, 4 clients with 10 each, give back and take" (compiled with AVX-512).

## Notes

- See the path `objects-that-depend-on-a-changed-one` if there are only some dozen things and all units that depend on one must be marked.
- The objects that become free are listed in another order by C and D than by A, B and E.
- Not exactly the same result: within the order in which the objects that became free are listed.
