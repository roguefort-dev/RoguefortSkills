# First of equal values in a sorted list

Problem: Find the first of several equal values in a sorted list.

Search words: conditional move, upper bound, lower bound

## Versions

- **A**: a binary search that stops at a match if the value before it is another one
- **B** `arrow-072`: a match is noted and the search goes on to the left until the range is empty
- **C**: one comparison in each step, equality is tested once at the end
- **D** `folly-044`: the range is halved without a branch, equality is tested at the end

## Go straight to

- size: any: **D** (`folly-044`). Gain over A 0.87-2.3x, B 0.82-1.25x, C 0.85-2.2x. Slower than A in "10000 numbers, each about 1000 times" (compiled with AVX-512), B in "100 numbers, each about 10 times" (compiled for plain x86-64), C in "10000 long texts, each about 1000 times" (compiled for plain x86-64).

## Notes

- See the path `both-ends-of-a-range` if the last of the equal values is wanted as well.
