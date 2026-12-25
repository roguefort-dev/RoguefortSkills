# Repeated operations in straight code

Problem: Find operations in a list of straight code that were worked out before with the same inputs, and turn them into copies.

Search words: value numbering, common subexpression, cse, hash table

## Versions

- **A** `sqlite-138`: a list of the known operations is searched for each new one, and entries whose variables are written again are taken out
- **B**: a hash table that is emptied at each call with unknown effects
- **C** `sqlite-052`: a hash table whose entries carry the number of the present generation and the versions of their variables, so nothing is ever taken out
- **D** `wasmtime-009`: each value gets a number, and the table is asked with the operation and the numbers of its inputs

## Go straight to

- size: 20 operations: **C** (`sqlite-052`). Gain over A 3.5-7.4x, B 1.17-1.61x, D 1.03-2.1x.
- size: 300 or 5,000 operations: **C** (`sqlite-052`). Gain over A 3.5-446x, B 0.98-17x, D 1.14-2.4x.
- Anything else: **C** (`sqlite-052`), the best over all measured cases without special needs. Gain over A 3.5-446x.

## Notes

- See the path `loads-repeated-in-straight-code` if loads from memory are repeated.
- See the path `expressions-simplified-while-built` if the list of expressions is only being built.
- D removes the most: it sees through copies, through variables that are written again, and through inputs that are swapped if the order does not matter. The others miss these.
- The code that came out ran at most a tenth faster here, where an interpreter ran it. Weigh the time of the pass against that.
- The number of a generation and the versions of the variables can wrap around: empty the table when one does.
- Only operations without effects may be replaced. A call with unknown effects must clear what is known.
- Not exactly the same result: within the code that comes out: A to C give the same one, D another one that computes the same values.
