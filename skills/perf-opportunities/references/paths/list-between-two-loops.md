# List between two loops

Problem: A first loop writes a list of numbers, and a second loop reads it and writes the result.

Search words: fusion, deforestation, temporary

## Versions

- **A**: the first loop runs to its end, then the second one
- **B** `highway-035`: both loops take turns on pieces of 1,024 items, with room for one piece between them
- **C** `sqlite-014`: one loop that writes the item into the list and at once reads it for the result
- **D** `sqlite-014`: one loop with a variable in the place of the list. Not if something else reads the list afterwards.

## Go straight to

- size: any: **D** (`sqlite-014`). Gain over A 1.22-2.0x, B 1.13-1.26x, C 1.02-1.61x.
  - If something else reads the list afterwards: **C** (`sqlite-014`). Gain over A 1.19-1.42x, B 0.70-1.20x. Slower than B in "a list of 4000000 between two loops" (compiled with AVX-512).

## Notes

- See the path `two-jobs-with-many-running-values` if the two loops share no result but keep many running values.
- See the path `two-results-from-one-input` if both loops read the same input and write a result each.
- Joining is allowed only if item i of the result needs nothing of the list beyond item i.
- With 1,000 items B is the same as A. With 4 million items and AVX-512, B was faster than C in both runs; compiled for plain x86-64 neither was in both.
