# Copies worth their size

Problem: Decide which loops of a program get a second copy without checks.

Search words: loop versioning, multiversioning, bounds check, code size

## Versions

- **A**: a loop is copied if this removes any check
- **B** `dotnet-144`: copied if its size is at most a third of the estimated cycles saved, and at most 400 nodes
- **C** `dotnet-144`: the same without the limit of 400 nodes
- **D** `skia-082`: copied if size times number of copies is at most 300, with a budget for the whole program
- **E**: copied if the loop has fewer than 100 nodes
- **F**: all loops sorted by gain for each node, the best taken until a budget is used up

## Go straight to

- use: little new code for the cycles saved; hits: the number of rounds is known, or up to four times off (fewest nodes): **E**. Gain over A 19x, B 1.65-1.74x, C 4.9-5.1x, D 1.52x, F 1.46-1.58x.
- use: little new code for the cycles saved; hits: nothing is known about the rounds (fewest nodes): **F**. Gain over A 52x, B 1.12x, C 1.12x, D 4.3x, E 2.8x.
- use: all possible savings, whatever the size (fewest of 100): **A**.

## Notes

- The numbers come from a counted model with made-up loops, not from a compiler.
- The rule by size alone (E) and the budget (D) add the least code, but they miss a large share of the possible savings when the rounds are known; B and C miss far less.
- Not exactly the same result: within the size and the speed of the program that is made; what it computes stays the same.
