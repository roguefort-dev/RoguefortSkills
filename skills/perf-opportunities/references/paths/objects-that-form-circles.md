# Objects that form circles

Problem: Find objects that only hold each other (a cycle collector).

## Versions

- **A**: references subtracted for all tracked objects, then a walk from those still held
- **B** `cpython-005`: objects that are surely alive are marked first, the rest examined closely
- **C** `cpython-005` + `redis-136`: the same, an object is requested from memory when it is found
- **D** `cpython-005` + `zstd-106`: the same, with a short queue behind the request
- **E** `cpython-004`: objects without outgoing references left out
- **F** `cpython-004` + `cpython-005` + `zstd-106`: all three

## Go straight to

- tens of thousands of objects or more: **F** (`cpython-004` + `cpython-005` + `zstd-106`). Faster than A 1.71-3.1x, B 1.08-2.2x, C 1.08-2.3x, D 1.0-1.34x, E 1.49-3.4x.
- about 2,000 objects: **C** (`cpython-005` + `redis-136`). Faster than A 2.8-3.5x, B 0.92-1.21x, D 1.02-1.4x, E 1.48-2.8x, F 0.88-1.35x. Slower in some cases than F (most in "2000 objects, 50% dead", plain x86-64).
