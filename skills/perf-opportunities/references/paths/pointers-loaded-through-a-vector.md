# Pointers loaded through a vector

Problem: A loop loads two or four pointers at once into a vector register, takes each one out and reads the object behind it.

Search words: simd, movq, pextrq, extract, gather

## Versions

- **A**: two pointers are loaded as a vector, then taken out one by one
- **B**: the same in the source, but the compiler may split the load into two single ones
- **C** `dpdk-083`: each pointer is loaded by itself into an ordinary register
- **D**: four pointers are loaded as a vector, then taken out one by one. Needs AVX2.

## Go straight to

- size: the objects lie in the first cache: **C** (`dpdk-083`). Gain over A 1.10-1.34x, B 0.92-1.12x, D 1.17-1.21x.
- size: the objects take some MB: **A**. Gain over B 1.01-1.04x, C 1.03x, D 0.99x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `pointers-followed-and-also-computed-with` if the vector is used for arithmetic too.
- In A, C and D the kind of the load was forced. Look at the machine code first: a compiler may have done C already.
- The versions take two or four pointers at a time; the rest of the list needs a loop of its own.
