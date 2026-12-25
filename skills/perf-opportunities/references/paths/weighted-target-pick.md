# Weighted target pick

Problem: Pick the next target of a list again and again, each in proportion to its weight.

Search words: weighted round-robin, alias method, smooth, scheduling

## Versions

- **A**: each pick adds its weight to the credit of every target, takes the one with the largest credit, and subtracts the total from it
- **B** `envoy-145`: a heap by due time; the first one is picked and gets a new time, 1 / weight later
- **C** `envoy-148`: a queue for each different weight; a random number chooses the queue, and inside it the targets take turns. Not if the weights change so often that a table for them never pays off. Not if one target may not be picked several times in a row by chance.
- **D**: a random number is looked up by a binary search in the running sums of the weights. Not if the weights change so often that a table for them never pays off. Not if one target may not be picked several times in a row by chance.
- **E** `envoy-144`: a table with one threshold and one second target for each place; a random place, a second random number and one comparison. Not if the weights change so often that a table for them never pays off. Not if one target may not be picked several times in a row by chance.
- **F** `envoy-144`: an order with each target as often as its weight says is written into an array when the weights change; a pick reads the next entry. Not if the weights change so often that a table for them never pays off. Not if the same order may not come again and again.

## Go straight to

- size: 4 targets: **F** (`envoy-144`). Gain over A 14-15x, B 16-18x, C 6.3-9.5x, D 6.9-7.0x, E 10x.
  - If the weights change so often that a table for them never pays off: **A**. Gain over B 1.04-1.28x.
- size: 64 or 2,000 targets; shape: 1 or 3 different weights: **F** (`envoy-144`). Gain over A 63-3363x, B 39-97x, C 4.8-8.8x, D 9.4-23x, E 7.4-10x.
  - If the weights change so often that a table for them never pays off: **B** (`envoy-145`). Gain over A 1.58-38x.
- size: 64 or 2,000 targets; shape: many different weights: **F** (`envoy-144`). Gain over A 64-3367x, B 38-95x, C 13-19x, D 9.3-23x, E 7.4-10x.
  - If the weights change so often that a table for them never pays off: **B** (`envoy-145`). Gain over A 1.68-35x.
- Anything else: **B** (`envoy-145`), the best over all measured cases without special needs. Gain over A 0.78-38x. Slower than A in "4 targets, many different weights" (compiled for plain x86-64).

## Notes

- The time to build the tables of C to F after a change was not measured.
- The array of F has as many entries as the sum of all weights: divide them by a common factor, or round them. If many clients start at its beginning, they all go to the same targets: start each at a random place.
- Not exactly the same result: within the order: each target gets its share, but A, B and F deal them out evenly, C, D and E by chance.
