# Sparse table of states

Problem: Look up the next state of a scanner in a table of 16-bit numbers for 365 states and 98 kinds of characters; most cells are 0 or repeat.

Search words: dfa, lexer, transposed, compressed table

## Versions

- **A**: a full table; the cells of one kind of character lie side by side
- **B**: a full table turned around; the cells of one state lie side by side
- **C** `skia-057`: for each state 2 bits for each kind of character, which choose among 0 and three stored values; states with more values keep a full row
- **D**: equal rows are stored once, with a list that names the row of each state
- **E** `harfbuzz-081`: each row is cut into blocks of 16 cells, equal blocks are stored once; a first table names the block
- **F** `sqlite-146`: the rows are laid over each other so that filled cells fall into holes; each cell names its state. A state keeps only the cells that differ from one common row, and that row answers for the others

## Go straight to

- use: the time for each character counts: **A**. Gain over B 0.99-1.17x, C 1.14-2.1x, D 0.98-1.56x, E 1.16-1.94x, F 0.92-1.57x.
- use: the size of the tables counts (fewest bytes): **F** (`sqlite-146`). Gain over A 20x, B 20x, C 3.9x, D 15x, E 4.2x.

## Notes

- See the path `machine-with-few-states` if there are few states, or the text is long and the steps are all that counts.
- See the path `property-of-a-character` if the table is indexed by one number, such as a character.
- F is small here because most states are the beginnings of keywords and differ from the row for names in a few cells only. Without the common row the same table was larger than the full one.
- The timed text ran through one table. In a program with many large tables the small forms leave more room in the cache. The times with other work between contain that work too.
- Test every cell of a packed table against the full one when it is made.
