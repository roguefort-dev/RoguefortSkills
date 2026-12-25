# Nested text assembly

Problem: Build a text with nested functions, where each puts the results of the inner ones into its own text.

Search words: string builder, concatenate, quadratic, visitor

## Versions

- **A**: each function joins its text with each inner result into a new string
- **B** `luajit-112`: each function collects the inner results, adds up the lengths and fills one string of the right size
- **C** `capnp-013`: all functions append pointers to their pieces to one list, which is joined once at the end. Not if each function has to return its text as a value of its own.
- **D** `capnp-013`: each function returns a node with its pieces and their total length; the outermost caller copies all of them once
- **E** `redis-088`: one growing buffer is handed down, each function appends to it. Not if each function has to return its text as a value of its own.

## Go straight to

- shape: nested up to about 10 deep: **E** (`redis-088`). Gain over A 2.2-32x, B 1.62-14x, C 1.23-5.5x, D 1.94-26x.
  - If each function has to return its text as a value of its own: **B** (`luajit-112`). Gain over A 1.02-3.1x, D 0.68-2.6x. Slower than D in "1,093 nodes, depth 6, 3 children each, labels of 200 bytes" (compiled with AVX-512).
- shape: nested hundreds deep: **E** (`redis-088`). Gain over A 24-85x, B 23-79x, C 0.89-2.1x, D 1.81-9.4x. Slower than C in "201 nodes, depth 200, 1 children each, labels of 2,000 bytes" (compiled for plain x86-64).
  - If each function has to return its text as a value of its own: **D** (`capnp-013`). Gain over A 2.5-42x, B 2.5-42x.
- Anything else: **D** (`capnp-013`), the best over all measured cases without special needs. Gain over A 0.60-42x. Slower than A in "1,093 nodes, depth 6, 3 children each, labels of 8 bytes" (compiled with AVX-512).

## Notes

- See the path `nested-lists-into-one-list` if the pieces are lists of numbers.
- C and D point into the pieces: these must stay alive and unchanged until the final copy.
- All versions call themselves for each level, so very deep nesting can overflow the call stack.
