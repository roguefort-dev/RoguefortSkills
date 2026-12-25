# Objects made at every start

Problem: Have the same thousands of small linked objects ready at each start of a program.

Search words: snapshot, mmap, relocation, arena, startup

## Versions

- **A**: all objects are made and linked by the program at each start
- **B** `memcached-065`: a ready image of the memory is copied, and all addresses in it are corrected in one pass
- **C** `sqlite-058`: the links in the image are distances from its start, so it is copied and nothing is corrected. Not if other code follows the links as plain addresses.
- **D** `sqlite-058` + `re2-063`: the image with distances is only read, and it is copied as a whole at the first change. Not if other code follows the links as plain addresses.
- **E** `sqlite-058`: the image with distances is only read, and each part of 4 KB is copied at the first change in it. Not if other code follows the links as plain addresses.
- **F** `sqlite-058`: the file with distances is mapped into memory; the system reads and copies its pages when they are used, and only a stamp at its start is checked. Not if other code follows the links as plain addresses.

## Go straight to

- use: the image is in memory and checked already, and the objects are only read or not used at all: **D** (`sqlite-058` + `re2-063`). Gain over A 39-63150x, B 6.4-9146x, C 3.8-4417x, E 1.07-44x.
  - If other code follows the links as plain addresses: **B** (`memcached-065`). Gain over A 6.1-6.9x.
- use: the image is in memory and checked already, and a few objects are changed: **E** (`sqlite-058`). Gain over A 22x, B 3.6x, C 2.1-2.2x, D 2.1-2.2x.
  - If other code follows the links as plain addresses: **B** (`memcached-065`). Gain over A 6.1x.
- use: the image is in memory and checked already, and most objects are read and many changed:
  - Compiled for plain x86-64: **C** (`sqlite-058`). Gain over A 1.72x, B 1.11x, D 1.09x, E 1.34x.
    - If other code follows the links as plain addresses: **B** (`memcached-065`). Gain over A 1.55x.
  - Compiled with AVX-512 allowed: **B** (`memcached-065`). Gain over A 1.56x, C 0.92x, D 0.98x, E 1.20x.
- use: each start reads the image from a file and checks it: **C** (`sqlite-058`). Gain over A 1.42-2.3x, B 1.06-1.33x, F 2.1-2.3x.
  - If other code follows the links as plain addresses: **B** (`memcached-065`). Gain over A 1.35-1.72x.
- Anything else: **B** (`memcached-065`), the best over all measured cases without special needs. Gain over A 1.35-6.9x.

## Notes

- See the path `table-of-each-instance` if it is a table without links.
- The image must come from the same version of the program. Store a version number or a check sum with it.
- If each start reads the file and checks all of it, little of the gain is left, because one object is made quickly here. Objects that take longer to make gain more.
- In the case with a file, B and C read it straight into their own memory. The file was in the cache of the system.
