# Table for three kinds of state

Problem: Look up in a table what happens when three states a, b and c meet; many states behave alike on one of the three axes.

Search words: dfa, equivalence class, table compression, 3d array

## Versions

- **A**: a cell for each combination of the three states
- **B**: states that behave alike on all three axes share one class number
- **C** `re2-041`: each axis has a table of its own from the state to a class, and the cells stand for classes
- **D** `opus-097`: equal rows along c are stored once; a table over a and b names the row

## Go straight to

- size: about 60 states (the full table has about 0.4 MB); use: speed counts: **A**. Gain over B 1.22-1.61x, C 1.13-1.68x, D 1.20-1.33x.
- size: about 240 states (the full table has about 27 MB); use: speed counts: **D** (`opus-097`). Gain over A 1.20-1.78x, B 1.77-3.0x, C 0.85-1.15x. Slower than C in "240 states, 12 x 9 x 20 ways, other data between" (compiled with AVX-512).
- use: the memory of the tables counts (fewest bytes): **C** (`re2-041`). Gain over A 96-5486x, B 91-4581x, D 4.5-33x.
- Anything else: **D** (`opus-097`), the best over all measured cases without special needs. Gain over A 0.75-1.78x. Slower than A in "60 states, 12 x 9 x 20 ways, other data between" (compiled with AVX-512).

## Notes

- See the path `state-table-of-a-pattern` if the table has the axes state and byte.
- See the path `properties-by-distance-to-the-edge` if the cells of a grid share a few records.
- With 240 states C and D take about the same time, and C needs much less memory.
- The classes are worked out once from the full table. States were asked for with a skewed choice, a few of them often.
