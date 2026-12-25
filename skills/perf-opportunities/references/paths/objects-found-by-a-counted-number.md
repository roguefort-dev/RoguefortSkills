# Objects found by a counted number

Problem: Find objects by numbers that a counter gave out.

Search words: slot map, ring buffer, sliding window, modulo

## Versions

- **A**: a hash table with open addressing and three remainders in each round
- **B** `liquiddsp-037`: the same table; the step is worked out once, and a subtraction wraps the index
- **C**: a hash table that gets its final size at the start
- **D** `duckdb-001`: one array over the range from the smallest to the largest number. Not if the smallest and the largest number are not known or the range keeps growing.
- **E** `entt-051`: a list of pages of 512 entries, each made when it is first touched
- **F** `entt-051`: the same pages under a root that gets one more level when the numbers grow

## Go straight to

- use: the time to find counts: **D** (`duckdb-001`). Gain over A 2.1-14x, B 4.0-11x, E 0.94-1.79x, F 1.09-4.8x.
  - If the smallest and the largest number are not known or the range keeps growing: **E** (`entt-051`). Gain over A 2.0-14x, B 3.4-11x, F 1.07-3.9x.
- use: the time to build counts: **D** (`duckdb-001`). Gain over C 2.2-3.5x, E 0.71-1.61x, F 1.17-4.3x. Slower than E in "20000 numbers, all in use: ns to build per object" (compiled for plain x86-64).
  - If the smallest and the largest number are not known or the range keeps growing: **E** (`entt-051`). Gain over C 1.79-3.7x, F 1.17-2.7x.
- use: memory counts; hits: most numbers of the range are in use (fewest bytes): **D** (`duckdb-001`). Gain over A 3.3-3.5x, B 3.3-3.5x, E 1.00-3.5x, F 1.01-4.6x.
  - If the smallest and the largest number are not known or the range keeps growing: **E** (`entt-051`). Gain over A 0.97-3.3x, B 0.97-3.3x, F 1.00-1.32x.
- use: memory counts; hits: one number in 50 is in use (fewest bytes): **A**. Gain over B 1.00x, D 15x, E 15-16x, F 15-16x.
- Anything else: **E** (`entt-051`), the best over all measured cases without special needs. Gain over A 2.0-14x.

## Notes

- See the path `few-records-for-many-numbers` if there are also loops over all records.
- See the path `map-from-small-codes` if the numbers are small codes and the values are small.
