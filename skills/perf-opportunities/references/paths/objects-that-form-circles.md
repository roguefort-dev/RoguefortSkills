# Objects that form circles

Problem: Find objects that only hold each other (a cycle collector).

## Versions

- **A**: references subtracted for all tracked objects, then a walk from those still held
- **B** `cpython-005`: objects that are surely alive are marked first, the rest examined closely
- **C** `cpython-005` + `redis-136`: the same, an object is requested from memory when it is found
- **D** `cpython-005` + `zstd-106`: the same, with a short queue behind the request
- **E** `cpython-004`: objects without outgoing references left out. Not if objects without outgoing references cannot be kept apart.
- **F** `cpython-004` + `cpython-005` + `zstd-106`: surely alive objects marked first, requests with a short queue, and objects without outgoing references left out. Not if objects without outgoing references cannot be kept apart.

## Go straight to

- size: tens of thousands of objects or more: **F** (`cpython-004` + `cpython-005` + `zstd-106`). Gain over A 1.71-3.1x, B 1.08-2.2x, C 1.08-2.3x, D 1.00-1.34x, E 1.49-3.4x.
  - If objects without outgoing references cannot be kept apart: **D** (`cpython-005` + `zstd-106`). Gain over A 1.41-3.1x, B 0.93-2.2x, C 0.93-2.3x.
- size: about 2,000 objects: **B** (`cpython-005`). Gain over A 2.3-3.6x, C 0.82-1.08x, D 0.88-1.52x, E 1.22-2.8x, F 0.75-1.36x. Slower than C in "2000 objects, 50% dead" (compiled with AVX-512), D in "2000 objects, 50% dead" (compiled for plain x86-64), F in "2000 objects, 50% dead" (compiled for plain x86-64).
- Anything else: **D** (`cpython-005` + `zstd-106`), the best over all measured cases without special needs.

## Notes

- The time to keep the list of objects without outgoing references is not in the timings.
- B, C, D and F need objects that are known to be alive, such as the roots.
- E and F do not report objects without outgoing references that hang on a dead circle: they go when the circle is freed.
