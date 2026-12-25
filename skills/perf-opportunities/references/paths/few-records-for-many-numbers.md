# Few records for many numbers

Problem: A record for some of many possible numbers, with look-ups by number and loops over all records.

Search words: sparse set, entity, component, ecs

## Versions

- **A**: an array with a pointer (or empty) for every number
- **B** `haproxy-012`: the same and a list of the numbers in use
- **C** `jemalloc-002`: the same and one bit for each number
- **D** `duckstation-099`: two levels, blocks made when needed
- **E** `entt-049`: records packed side by side, and an array from number to place
- **F** `folly-080`: records packed side by side, and a hash table from number to place

## Go straight to

- use: speed counts: **E** (`entt-049`). Gain over A 0.82-656x, B 0.80-25x, C 0.81-26x, D 1.15-571x, F 0.86-7.2x. Slower than A in "2000 numbers, 80% with a record of 96 bytes: look-up" (compiled with AVX-512), B in "2000 numbers, 80% with a record of 96 bytes: look-up" (compiled with AVX-512), C in "2000 numbers, 80% with a record of 96 bytes: look-up" (compiled with AVX-512), F in "200000 numbers, 0.5% with a record of 96 bytes: fill and empty" (compiled for plain x86-64).
- use: memory counts; hits: a tenth of the numbers or fewer have a record (fewest bytes a number): **F** (`folly-080`). Gain over A 1.76-67x, B 1.80-68x, C 1.77-68x, D 1.76-50x, E 1.25-34x.

## Notes

- See the path `map-from-small-codes` if nothing loops over the records.
- See the path `any-entry-taken-until-none-is-left` if entries are only put in and taken out, in any order.
- See the path `scattered-cases` if only few numbers are known and each has a target of its own.
- See the path `record-of-an-id` if an id can be out of date, or objects move between tables.
- For look-ups alone in a small table, the plain array of pointers is as fast.
- E and F move records when the array grows or one is deleted: keep the number of a record, not a pointer to it.
- Not exactly the same result: within the order in which a loop meets the records.
