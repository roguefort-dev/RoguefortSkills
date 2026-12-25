# State table of a pattern

Problem: Run an automaton over a text: for each byte find the next state.

Search words: dfa, regex, utf-8, state machine, transition

## Versions

- **A**: the ranges of the state are compared with the byte one after the other
- **B**: the ranges of the state are searched by halves
- **C**: a table with 256 next states for each state. Takes more memory.
- **D** `re2-041`: a table maps each byte to its class, and each state has a row with one entry for each class
- **E** `re2-041`: the same, with rows of a power of two and states of 16 bits that are already multiplied by the row length. Not if states times row length can be larger than 65,536.
- **F** `re2-041` + `re2-044`: as D, and after every 8 bytes a test whether the automaton is in the state it never leaves

## Go straight to

- size: any: **E** (`re2-041`). Gain over A 1.99-8.6x, B 3.7-12x, C 1.10-1.42x, D 1.41-1.50x, F 1.30-1.50x.
  - If states times row length can be larger than 65,536: **C**. Gain over A 1.71-7.7x, B 3.2-11x, D 1.00-1.29x, F 0.92-1.29x.
    - If memory is tight: **D** (`re2-041`). Gain over A 1.33-6.0x, B 2.5-8.2x, F 0.92-1.00x.

## Notes

- See the path `rising-labels-in-the-ranges-of-a-state` if one state is asked for many letters in rising order.
- See the path `table-for-three-kinds-of-state` if the table has three axes.
- E saves the multiplication, and its entries are half as wide as those of D.
- F gains only if many texts fail early: the texts here were read to their end.
- Before a byte is used as an index, check that it is a byte: letters outside ASCII need an automaton over bytes, or a map from letters to classes.
