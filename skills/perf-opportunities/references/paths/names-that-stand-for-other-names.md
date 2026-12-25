# Names that stand for other names

Problem: In a program where each value has a number, find the joins whose inputs are all the same value; such a join gets the number of that value.

Search words: union-find, phi, ssa

## Versions

- **A**: the numbers of the inputs are compared as they are written, in one round. Not exact.
- **B** `wasmtime-001`: a list says for which other value a number stands; it is asked when an input is read
- **C** `wasmtime-001` + `box2d-011`: the same, and each search shortens the links that it went along
- **D**: after each round all inputs are written anew with the final numbers, until nothing changes
- **E** `wasmtime-001`: the list is asked, but there is only one round. Not if a join can come before one of the joins that it names.

## Go straight to

- use: all such joins are wanted (most % of the joins): **B** (`wasmtime-001`). Gain over A 1.42-2.1x, C 1.00x, D 1.00x, E 1.00-1.34x.
- order: each join comes after those that it names; use: the time counts more than finding all: **A**. Gain over B 3.0-4.4x, C 3.2-4.8x, D 5.0-15x, E 1.86-2.9x.
  - If the result must be exact: **E** (`wasmtime-001`). Gain over B 1.46-1.67x, C 1.57-1.96x, D 2.5-6.7x.
    - If a join can come before one of the joins that it names: **B** (`wasmtime-001`). Gain over C 1.05-1.18x, D 1.55-4.0x.
- order: joins in any order; use: the time counts more than finding all: **A**. Gain over B 4.9-12x, C 5.2-13x, D 5.3-10x, E 1.44-1.93x.
  - If the result must be exact: **E** (`wasmtime-001`). Gain over B 3.4-6.2x, C 3.6-6.5x, D 3.6-5.2x.
    - If a join can come before one of the joins that it names: **D**. Gain over B 0.93-1.27x, C 0.97-1.36x.
- Anything else: **B** (`wasmtime-001`), the best over all measured cases without special needs. Gain over A 0.08-0.33x. Slower than A in "1 million values, in any order, inputs from close by, per join" (compiled with AVX-512).

## Notes

- Compare the numbers behind the links, never the numbers as written, wherever two values are tested for equality.
- Links must always lead to an older value, or they can form a ring. In a loop a join can name itself: leave that input out of the comparison. The joins measured here name only older values.
- One round is enough if each join comes after those that it names. In any other order one round misses about a quarter of the joins.
- Not exactly the same result: within which joins are found: the comparison of the numbers as written misses those whose inputs are equal only because another join was found.
