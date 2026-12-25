# States saved before each block

Problem: Walk over the blocks of a program with a state for each register, and go back to the start of a loop with the joined state until nothing changes.

Search words: dataflow, verifier, abstract interpretation, fixpoint

## Versions

- **A**: a copy of the whole state is made before each block
- **B**: the same copies, one behind the other in one array that is kept between the calls
- **C** `bun-053`: one state is changed in place, and a copy is made only before blocks to which a loop comes back
- **D** `bun-053`: the same, with the copies in one array that is kept between the calls
- **E** `re2-063`: the saved state is a shared reference, copied at the first change after it
- **F** `jpegturbo-009`: every overwritten value is noted; at the end of a loop the state before its first block is worked out backwards from the notes

## Go straight to

- size: up to 512 registers, or up to 200 blocks, or any size without loops: **D** (`bun-053`). Gain over A 2.4-321x, B 0.98-44x, C 0.97-3.8x, E 3.1-379x, F 1.09-1.86x.
- size: thousands of registers and thousands of blocks; shape: with loops: **F** (`jpegturbo-009`). Gain over A 7.3-81x, B 2.3-11x, C 1.43-3.8x, D 0.95-1.48x, E 7.4-81x.
- size: hundreds of registers and more; shape: with loops; use: the memory for saved states counts (fewest KB): **F** (`jpegturbo-009`). Gain over A 39-315x, B 39-315x, C 1.57-127x, D 1.57-127x, E 39-315x.
- Anything else: **D** (`bun-053`), the best over all measured cases without special needs. Gain over A 2.4-321x.

## Notes

- See the path `saves-around-each-item` if each item is surrounded by save and restore.
- See the path `nodes-visited-until-stable` if the order of the visits is open.
- See the path `facts-spread-over-a-flow-graph` if the order in which the nodes are visited is open.
- C and D have to know before the walk to which blocks a loop comes back.
- The loops here do not lie inside each other. With loops inside loops every version must also join the state into the saved one each time it comes to the start of a loop, and in F the notes of an outer loop must be kept until its end.
- Every block here changes the state, so E copies as often as A. If nearly all blocks change nothing, E is faster than A and B, but still not faster than C.
- Large states in A and E: most of the time goes into new memory. Keep the freed copies and use them again.
