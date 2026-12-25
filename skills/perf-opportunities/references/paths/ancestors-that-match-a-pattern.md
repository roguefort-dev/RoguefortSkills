# Ancestors that match a pattern

Problem: For every node of a tree: does the path from the root to it match a pattern (kinds that must follow each other from the outside in, with others between them, the last one being the node)?

Search words: recursion, css selector, descendant

## Versions

- **A**: a recursive function cuts the last element off the path (and off the pattern) and copies the rest into a new list
- **B**: the kind of the node itself is tested first, then as before
- **C** `filament-051`: the same recursion with views (address and length) into the two lists
- **D** `filament-051`: a loop: one index goes up the path, another one back through the pattern
- **E** `mesen2-115`: on the way down each level keeps for each pattern how many of its parts the ancestors have matched. Not if single nodes are asked, without a walk from the root down.

## Go straight to

- hits: the last part fits about 1 of 100 nodes: **D** (`filament-051`). Gain over A 21-279x, B 1.57-17x, C 0.97-1.41x, E 1.15-3.2x.
- hits: the last part fits 1 of 10 nodes; size: paths of about 20 or fewer: **D** (`filament-051`). Gain over A 23-202x, B 7.4-41x, C 0.83-1.27x, E 0.87-2.2x. Slower than C in "paths of 20, 4 parts, last fits 10%, 1 pattern" (compiled for plain x86-64), E in "paths of 20, 4 parts, last fits 10%, 20 patterns" (compiled for plain x86-64).
- hits: the last part fits 1 of 10 nodes; size: paths of hundreds: **E** (`mesen2-115`). Gain over A 64-119x, B 71-121x, C 1.32-2.2x, D 1.63-2.7x.
  - If single nodes are asked, without a walk from the root down: **C** (`filament-051`). Gain over A 48-56x, B 45-57x, D 1.23-1.28x.
- hits: the last part fits every second node: **E** (`mesen2-115`). Gain over A 23-806x, B 19-800x, C 1.03-10x, D 0.98-15x.
  - If single nodes are asked, without a walk from the root down: **C** (`filament-051`). Gain over A 15-104x, B 12-93x, D 0.92-1.63x.
- Anything else: **C** (`filament-051`), the best over all measured cases without special needs. Gain over A 15-205x.

## Notes

- Taking the first match that comes is right only while anything may stand between two parts: "direct parent" needs more care in all versions.
- An empty pattern and an empty path need an answer of their own: the versions do not treat them alike.
