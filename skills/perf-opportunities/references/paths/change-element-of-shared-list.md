# Change element of shared list

Problem: Replace one element of a packed list (length byte and text for each element) that others may still hold in its old state.

Search words: listpack, copy-on-write, in-place, memmove, reference count

## Versions

- **A**: the whole list is copied, then the old element is cut out and the new one put in, with two moves of the rest
- **B**: a new buffer is written in one pass: the part before, the new element, the part after
- **C** `mgba-117`: the list is copied only if somebody else holds it; then cut out and put in
- **D** `mgba-117` + `redis-090`: the same, and an element of the same length is written over the old one
- **E** `mgba-117` + `redis-090`: the same, and for another length the rest is moved once
- **F** `mgba-117` + `redis-090`: nobody else holds it: in place with at most one move; somebody does: a new buffer in one pass

## Go straight to

- use: nobody else holds the list, or only now and then: **F** (`mgba-117` + `redis-090`). Gain over A 1.80-9.5x, B 1.24-8.5x, C 1.12-2.8x, D 1.00-1.38x, E 0.89-1.24x. Slower than E in "16 elements, 0% same length, held by others 0%, ns per change" (compiled for plain x86-64).
- use: somebody holds the old list at nearly every change: **B**. Gain over A 1.17-1.86x, C 1.18-1.87x, D 0.99-1.85x, E 0.99-1.77x, F 0.99-1.02x.
- Anything else: **F** (`mgba-117` + `redis-090`), the best over all measured cases without special needs. Gain over A 1.14-9.5x.

## Notes

- See the path `sets-that-follow-branches` if there is one set for each variable, and the states of several arms are joined.
- The test for "nobody else" must be safe against a thread that takes a new reference at the same moment: a count of one that only its owner can raise.
- In place needs room behind the list when it grows, else the buffer is moved after all.
