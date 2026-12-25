# Formula over boxed numbers

Problem: A machine computes a formula over number objects with a count of their references.

Search words: in-place, bignum, free list

## Versions

- **A**: each step allocates an object for its result and counts references up and down
- **B** `redis-067`: whole numbers up to about a thousand have objects made in advance
- **C** `haproxy-059`: freed objects go on a list of at most 100 and are taken from there
- **D** `seastar-044`: the same list without a limit. Not if the memory must go back after a peak.
- **E** `haproxy-059` + `redis-090`: the list, and an operand that nobody else holds takes the result
- **F** `haproxy-059` + `redis-090` + `rocksdb-167`: the same, and variables and constants are used without counting. Not if a variable can get a new value or be freed while the formula runs.
- **G** `haproxy-059` + `redis-090` + `rocksdb-167` + `redis-067`: the same, and small numbers made in advance. Not if a variable can get a new value or be freed while the formula runs.
- **H** `duckdb-113`: the formula runs on plain numbers; one object is allocated for the end result. Not if the kind of the numbers is only known at each step.
- **I** `haproxy-059` + `duckdb-113`: the formula runs on plain numbers; the one object for the end result comes from a list of at most 100 freed objects. Not if the kind of the numbers is only known at each step.
- **J** `redis-090`: no list; an operand that nobody else holds takes the result

## Go straight to

- size: any: **I** (`haproxy-059` + `duckdb-113`). Gain over A 46-55x, B 24-50x, C 7.3-8.9x, D 7.0-8.0x, E 6.9-8.1x, F 6.4-7.7x, G 6.7-9.4x, H 8.0-11x, J 21-30x.
  - If the kind of the numbers is only known at each step: **C** (`haproxy-059`). Gain over A 6.0-6.8x, B 3.0-6.8x, D 0.90-0.95x, E 0.91-0.99x, F 0.87-0.97x, G 0.88-1.15x, J 2.8-4.1x. Slower than D in "whole numbers, small" (compiled for plain x86-64), F in "whole numbers, small" (compiled for plain x86-64), G in "whole numbers, large" (compiled with AVX-512).

## Notes

- See the path `sum-of-number-objects` if a list of number objects is added up.
- The list and the counts are for one thread.
- Nearly all of the time is the allocator. Once a list serves the objects, overwriting an operand saves nothing more.
