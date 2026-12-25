# Global names of a running program

Problem: Read a global name: from the table of the module, or if it is not there from the table of built-in names.

Search words: inline cache, dictionary, builtins, invalidation

## Versions

- **A**: both tables are searched at each read
- **B** `sqlite-087`: each place in the code keeps the value and the versions of both tables
- **C** `sqlite-087` + `sqlite-137`: the same, stored in the code behind the instruction. Not if the code cannot be written, or several threads run it.
- **D** `sqlite-087`: each place keeps the position in the table; only a new name changes the version
- **E** `mgba-084`: each place keeps the value and one number that counts the changes of all tables
- **F** `envoy-079`: each name has a numbered cell that holds the value. Not if a table of the module can be replaced or changed without the cells.

## Go straight to

- rate: new values are so rare that each place is read many times between two of them: **F** (`envoy-079`). Gain over A 1.91-2.9x, B 0.87-1.67x, C 0.84-1.57x, D 1.10-1.53x, E 0.86-1.33x. Slower than B in "4000 places, new value never" (compiled for plain x86-64), C in "4000 places, new value never" (compiled for plain x86-64), E in "4000 places, new value never" (compiled for plain x86-64).
  - If a table of the module can be replaced or changed without the cells: **E** (`mgba-084`). Gain over A 1.83-2.7x, B 0.91-1.39x, C 0.95-1.31x, D 0.92-1.32x.
- rate: a variable gets a new value before most places are read again: **F** (`envoy-079`). Gain over A 1.50-3.0x, B 2.7-6.8x, C 2.8-5.7x, D 1.13-4.0x, E 2.3-6.7x.
  - If a table of the module can be replaced or changed without the cells: **A**. Gain over B 1.52-2.2x, C 1.73-2.2x, D 0.72-1.72x, E 1.41-2.2x. Slower than D in "4000 places, new value after 1,000 reads" (compiled for plain x86-64).
- Anything else: **D** (`sqlite-087`), the best over all measured cases without special needs. Gain over A 0.58-2.0x. Slower than A in "4000 places, new value after 10 reads" (compiled with AVX-512).

## Notes

- See the path `is-this-message-wanted` if the question is whether a message of some level is wanted.
- See the path `target-that-is-seldom-replaced` if each place in the code knows its target and no name is looked up.
- In F a new variable must take over the cell of the built-in name, and give it back when it is deleted.
- Versions are numbers of 32 bits: clear the stored ones when the count wraps around. Names are numbers with a stored hash.
- Take the versions of all tables from one counter, or two tables can have the same one. Deleting a name must change it too, and in D also making the table larger.
- In B, D and E each thread needs its own stored places.
- Put the comparison of the versions into the loop itself and the search into a function of its own: a call for each read costs more than the comparison.
