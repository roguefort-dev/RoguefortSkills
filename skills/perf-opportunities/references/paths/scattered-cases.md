# Scattered cases

Problem: Find the target for a number among some or thousands of known numbers that lie far apart, often in short runs of neighbours.

Search words: jump table, interval, opcode

## Versions

- **A**: one comparison after the other
- **B** `curl-012`: all numbers are sorted, and a binary search finds the number
- **C** `wasmtime-038`: a binary search finds the run of neighbours, and the place inside the run leads to the target
- **D** `haproxy-009`: a multiplier was searched so that no two numbers get the same place in a table of 2 to 8 times as many places; one comparison confirms the number. Not if the numbers are not known long before, as a search for the table takes long.
- **E** `duckstation-099`: the high bits choose a page of 64 targets, the low bits an entry; all empty pages are one. Takes more memory.

## Go straight to

- size: up to about 25 runs or 230 numbers; hits: most numbers are found: **E** (`duckstation-099`). Gain over A 12-29x, B 19-34x, C 8.0-21x, D 1.02-1.06x.
  - If memory is tight: **D** (`haproxy-009`). Gain over A 11-27x, B 18-32x, C 7.9-20x.
    - If the numbers are not known long before, as a search for the table takes long: **C** (`wasmtime-038`). Gain over A 1.34-1.44x, B 1.54-2.3x.
- size: up to about 25 runs or 230 numbers; hits: most numbers are not found: **D** (`haproxy-009`). Gain over A 9.4-61x, B 16-33x, C 9.8-23x, E 2.1-2.4x.
  - If the numbers are not known long before, as a search for the table takes long: **E** (`duckstation-099`). Gain over A 4.1-29x, B 6.8-16x, C 4.1-11x.
    - If memory is tight: **C** (`wasmtime-038`). Gain over A 0.95-2.8x, B 1.43-1.67x.
- size: hundreds of single numbers, or thousands of runs: **E** (`duckstation-099`). Gain over A 24-27x, B 14-51x, C 14-36x.
  - If memory is tight: **C** (`wasmtime-038`). Gain over A 0.74-1.85x, B 0.96-1.48x. Slower than A in "200 single values, 200 values, 95 in 100 found, per lookup" (compiled with AVX-512).
- use: the size of the table counts; shape: runs of neighbours (fewest bytes): **C** (`wasmtime-038`). Gain over A 1.50-1.77x, B 1.50-1.77x, D 5.3-7.4x, E 5.6-13x.
- use: the size of the table counts; shape: single numbers (fewest bytes): **A**. Gain over B 1.00x, C 1.50x, E 71x.
- Anything else: **C** (`wasmtime-038`), the best over all measured cases without special needs. Gain over A 0.74-2.8x. Slower than A in "200 single values, 200 values, 95 in 100 found, per lookup" (compiled with AVX-512).

## Notes

- See the path `property-of-a-character` if the numbers are characters.
- See the path `few-records-for-many-numbers` if many numbers share few targets.
- See the path `texts-for-known-numbers` if each number has a text.
- No multiplier was found for 200 single numbers and none was looked for with thousands of runs, so D was not timed there.
- The first level of E has an entry for each 64 numbers up to the largest one: limit the largest number, or use a third level.
- With single numbers nearly each one gets a page of its own in E.
- If a few numbers make up most of the questions, test these first.
- A had the most frequent numbers first. In another order it is slower.
