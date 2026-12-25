# Names through a chain of scopes

Problem: Find a name in a chain of nested scopes, from the innermost one outwards.

Search words: symbol table, bloom filter

## Versions

- **A**: the table of each scope is asked in turn
- **B** `mgba-197`: each scope holds a word of bits for its names; the table is asked only if two bits of the name are set
- **C** `mgba-197`: the same with four words, and one bit in each
- **D** `dolphin-125`: one table for all scopes; scope and name together are the key, and it is still asked once for each scope
- **E** `jemalloc-006`: 256 answers are remembered by scope and name in front of the search

## Go straight to

- use: the same scopes again and again: **E** (`jemalloc-006`). Gain over A 2.1-3.0x, B 1.93-2.4x, C 1.08-2.1x, D 3.8-4.6x.
- use: thousands of different scopes, each used little: **C** (`mgba-197`). Gain over A 1.37-3.8x, B 1.15-3.0x, D 2.3-9.2x, E 1.44-4.3x.
- Anything else: **C** (`mgba-197`), the best over all measured cases without special needs. Gain over A 1.32-3.8x.

## Notes

- See the path `names-in-nested-blocks` if scopes begin and end while the search goes on.
- See the path `one-of-many-allowed-combinations` if a combination of several values is looked up in one fixed list, without scopes.
- See the path `state-machines-over-a-text` if many small state machines run over one list and most of them do nothing for most entries.
- Remembered answers and bits must follow every new name in a scope; a remembered "not found" too.
