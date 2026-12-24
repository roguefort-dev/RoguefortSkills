# Few records for many numbers

Problem: A record for some of many possible numbers, with look-ups by number and loops over all records.

## Versions

- **A**: an array with a pointer (or empty) for every number
- **B** `haproxy-012`: the same and a list of the numbers in use
- **C** `jemalloc-002`: the same and one bit for each number
- **D** `duckstation-099`: two levels, blocks made when needed
- **E** `entt-049`: records packed side by side, and an array from number to place
- **F** `folly-080`: records packed side by side, and a hash table from number to place

## Go straight to

- loops and look-ups both matter: **E** (`entt-049`). Faster than A 0.79-629x, B 0.8-26x, C 0.82-27x, D 1.16-541x, F 0.86-8.0x. Slower in some cases than A (most in "2000 numbers, 80% with a record of 96 bytes: look-up", all instructions), B (most in "2000 numbers, 80% with a record of 96 bytes: look-up", all instructions), C (most in "2000 numbers, 80% with a record of 96 bytes: look-up", all instructions), F (most in "200000 numbers, 0.5% with a record of 96 bytes: fill and empty", plain x86-64). For look-ups alone in a small table, A is as fast.
- memory matters and few numbers have a record: **F** (`folly-080`). Faster than A 1.16-658x, B 1.07-19x, C 1.24-25x, D 1.21-567x, E 0.88-1.05x. Slower in some cases than E (most in "200000 numbers, 80% with a record of 96 bytes: loop over all", all instructions). It takes 2 to 34x less memory than D when 10% or fewer are in use, look-ups are slower.

## Notes

- If nothing loops over the records, see the path `map-from-small-codes`.
