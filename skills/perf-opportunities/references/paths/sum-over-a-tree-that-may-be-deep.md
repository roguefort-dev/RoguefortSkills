# Sum over a tree that may be deep

Problem: Add up all numbers in a tree of nested lists; an input can be nested so deeply that plain recursion runs out of stack.

Search words: explicit stack, iterator, traversal, flatten

## Versions

- **A**: a stack of open lists on the heap, made new for each tree
- **B** `curl-019` + `bevy-110`: one stack that is kept between trees; all children of a list are pushed at once. Not if the children must be visited from first to last.
- **C**: recursion that looks at the room left on the stack and goes on as A when it gets small
- **D**: recursion that counts its levels and goes on as A after 1,000 of them
- **E**: plain recursion without a test. Goes wrong for some inputs.

## Go straight to

- shape: small trees that are not deep: **D**. Gain over A 1.21-1.28x, B 0.98-1.00x, C 1.02-1.03x, E 0.96-0.99x.
- shape: large trees, or trees nested thousands of levels deep: **B** (`curl-019` + `bevy-110`). Gain over A 1.07-1.27x, C 1.06-1.26x, D 1.04-1.25x, E 1.03-1.06x.
  - If the children must be visited from first to last: **A**. Gain over C 0.98-1.01x, D 0.95-1.00x, E 0.94-0.97x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `nested-lists-into-one-list` if the numbers are written into one list.
- See the path `stack-of-halving-search` if the depth has a small known limit.
- E was not run on the deep trees, since it ends the program there.
- The kept stack of B stays as large as the largest tree has made it.
- Work that must be done after the children of a list needs a mark on the stack in B.
