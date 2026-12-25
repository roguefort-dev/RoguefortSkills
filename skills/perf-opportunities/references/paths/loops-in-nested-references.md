# Loops in nested references

Problem: Walk a structure whose parts refer to other parts, and stop if a part contains itself.

Search words: cycle, recursion, visited set, depth

## Versions

- **A**: the parts on the way down are in a hash set
- **B**: the parts on the way down are in a list that is searched for each part
- **C**: a mark in each part, set on the way down and cleared on the way up. Not if the parts can neither be written nor have small numbers for a list of marks, or if walks share their marks.
- **D** `netty-011`: each part is compared with the one at half the depth of the path
- **E** `netty-011`: the same slow pointer, moved through records on the stack
- **F**: only a counter of the depth with a limit of 1,024. Not if honest input can be nested deeper than a fixed limit.
- **G** `esbuild-003`: all parts are checked once with three states for each part, then the walk runs without tests. Not if the parts can neither be written nor have small numbers for a list of marks, or if walks share their marks.

## Go straight to

- shape: trees or chains, no part is shared: **F**. Gain over A 3.0-9.6x, B 1.22-6.3x, C 1.03-1.35x, D 1.02-1.48x, E 1.17-1.88x, G 1.70-2.5x.
  - If honest input can be nested deeper than a fixed limit: **D** (`netty-011`). Gain over A 2.8-6.8x, B 1.13-6.1x, C 0.86-1.11x, E 1.03-1.29x, G 1.56-2.1x. Slower than C in "depth 6, 3 wide, ns per part" (compiled with AVX-512).
- shape: parts are shared by many others: **G** (`esbuild-003`). Gain over A 9.1-9.3x, B 2.4-2.5x, C 1.34-1.46x, D 1.35-1.40x, E 1.61-1.62x, F 1.07-1.10x.
  - If the parts can neither be written nor have small numbers for a list of marks, or if walks share their marks: **F**. Gain over A 8.3-8.6x, B 2.2-2.3x, D 1.22-1.30x, E 1.46-1.50x.
    - If honest input can be nested deeper than a fixed limit: **D** (`netty-011`). Gain over A 6.6-6.8x, B 1.76-1.81x, E 1.16-1.20x.
- shape: a loop is there: **C**. Gain over A 3.5-4.8x, B 0.97-1.35x, D 1.24-1.62x, E 1.55-2.1x, F 21-214x, G 0.96-1.07x.
  - If the parts can neither be written nor have small numbers for a list of marks, or if walks share their marks: **B**. Gain over A 2.8-4.9x, D 1.20-1.28x, E 1.56-1.61x, F 17-219x.
- Anything else: **D** (`netty-011`), the best over all measured cases without special needs. Gain over A 2.3-6.8x.

## Notes

- See the path `list-for-each-level-of-a-recursion` if the walk also makes a list for each part.
- See the path `hash-of-a-nested-value` if the walk makes a hash of the value.
- A limit on the depth does not bound the work: shared parts can still be visited very many times.
- Not exactly the same result: within how many parts are visited before a loop is seen.
