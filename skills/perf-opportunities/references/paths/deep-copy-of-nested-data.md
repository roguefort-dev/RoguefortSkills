# Deep copy of nested data

Problem: Copy nested lists in depth; a list that is used twice must be used twice in the copy as well.

Search words: clone, intern, identity map

## Versions

- **A**: for every value, also a number: depth counted, table of copied objects searched, handler for the type looked up
- **B** `sqlite-012`: numbers and texts are returned at once; lists take all steps
- **C** `sqlite-012`: the same, and the table of copied lists is asked only for lists with more than one owner
- **D** `postgresql-111` + `sqlite-012`: no table: the new copy is noted in the old list, and the notes are taken away at the end
- **E** `croaring-075`: lists refer to each other by number in a few arrays; the copy is a copy of the arrays. Needs a storage order of its own.

## Go straight to

- size: any: **E** (`croaring-075`). Gain over A 5.8-92x, B 5.1-85x, C 4.1-63x, D 4.1-62x.
  - If the storage order is given: **C** (`sqlite-012`). Gain over A 1.34-2.0x, B 1.25-1.58x, D 0.93-1.00x.

## Notes

- C needs a true count of owners for each list. D was measured with it too: it notes only lists with more than one owner; without the count it must note every list.
- E copies everything in the arrays: keep one set of arrays for each value that is copied as a whole.
- D writes into the lists that it copies: no other thread may read or copy them at that time, and the notes must go away after an error too.
- A and B refuse nesting above a limit; C, D and E do not count the depth. Keep the limit in C and D if the data comes from outside, or deep nesting overflows the stack.
