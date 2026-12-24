# Groups split again and again

Problem: Find the smallest state machine: split groups of states until all states of a group behave alike.

## Versions

- **A**: a list of members for each group; at a split both parts are built anew and the marked part gets the new number
- **B** `vectorscan-032`: the same lists, but the smaller part gets the new number
- **C** `vectorscan-032` + `faiss-021`: the same, and the hits of each group are counted in a hash map instead of an array
- **D**: one array with all states, each group is a range of it; marked members are swapped to the front of their range, and the marked part gets the new number
- **E** `vectorscan-032`: the same array, and the smaller part gets the new number
- **F** `vectorscan-032`: the same array, but with one round for each of the 256 values of a byte, although many of them behave alike in all states

## Go straight to

- size: about 200 states; shape: most steps lead to a few states: **A**. Gain over B 0.98-0.99x, C 1.96-1.99x, D 1.29-1.31x, E 1.28-1.30x, F 59-75x.
- size: about 200 states; shape: steps lead anywhere, or in a line: **E** (`vectorscan-032`). Gain over A 1.18-4.4x, B 1.14-4.4x, C 1.81-5.3x, D 1.00-1.06x, F 41-48x.
- size: thousands of states: **E** (`vectorscan-032`). Gain over A 1.63-30x, B 1.84-30x, C 2.1-30x, D 0.99-1.05x, F 29-44x.
- Anything else: **E** (`vectorscan-032`), the best over all measured cases without special needs.

## Notes

- A to E work with one round for each class of bytes that behave alike in all states. The classes are known before; the time to find them is not measured.
- In A, B and C a split walks through all members of the group, so the steps can grow with the square of the number of states. In D and E it costs only as much as the marked members.
- States that the start can never reach must be removed before, or the machine is not the smallest one.
- Not exactly the same result: within the numbers of the groups.
