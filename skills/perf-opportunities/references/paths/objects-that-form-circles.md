# Objects that form circles

Problem: Find objects that only hold each other (a cycle collector).

Search words: cycle detection, trial deletion, reference count

## Versions

- **A**: references subtracted for all tracked objects, then a walk from those still held
- **B** `cpython-005`: objects that are surely alive are marked first, the rest examined closely
- **C** `cpython-005` + `redis-136`: the same, an object is requested from memory when it is found
- **D** `cpython-005` + `zstd-106`: the same, with a short queue behind the request
- **E** `cpython-004`: objects without outgoing references left out. Not if objects without outgoing references cannot be kept apart.
- **F** `cpython-004` + `cpython-005` + `zstd-106`: surely alive objects marked first, requests with a short queue, and objects without outgoing references left out. Not if objects without outgoing references cannot be kept apart.

## Go straight to

- size: tens of thousands of objects or more: **F** (`cpython-004` + `cpython-005` + `zstd-106`). Gain over A 1.89-2.8x, B 1.07-2.1x, C 1.07-2.1x, D 0.98-1.34x, E 1.50-3.1x.
  - If objects without outgoing references cannot be kept apart: **D** (`cpython-005` + `zstd-106`). Gain over A 1.42-2.9x, B 0.91-2.1x, C 0.91-2.2x.
- size: about 2,000 objects:
  - Compiled for plain x86-64: **F** (`cpython-004` + `cpython-005` + `zstd-106`). Gain over A 3.0-3.7x, B 1.28-1.37x, C 1.10-1.12x, D 1.09-1.20x, E 1.68-3.0x.
    - If objects without outgoing references cannot be kept apart: **C** (`cpython-005` + `redis-136`). Gain over A 2.8-3.3x, B 1.14-1.25x, D 1.00-1.07x.
  - Compiled with AVX-512 allowed: **B** (`cpython-005`). Gain over A 2.3-3.2x, C 0.91-0.99x, D 1.20-1.48x, E 1.30-2.4x, F 0.92-1.15x.
- Anything else: **D** (`cpython-005` + `zstd-106`), the best over all measured cases without special needs. Gain over A 1.42-3.1x.

## Notes

- The time to keep the list of objects without outgoing references is not in the timings.
- B, C, D and F need objects that are known to be alive, such as the roots.
- E and F do not report objects without outgoing references that hang on a dead circle: they go when the circle is freed.
