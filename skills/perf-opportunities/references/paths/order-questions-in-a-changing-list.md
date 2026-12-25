# Order questions in a changing list

Problem: Answer whether item A comes before item B in a linked list that gets new items in between.

Search words: renumber, skip list, order maintenance

## Versions

- **A**: rising numbers with a step of 10; an insertion pushes the numbers behind it along until they fit again
- **B** `wasmtime-002`: the same, but when 100 numbers have been pushed the whole list gets new numbers
- **C** `wasmtime-002`: the same, but the new item first takes the middle of the gap, if there is one
- **D**: 64-bit numbers with wide gaps; a new item takes the middle of the gap, and the whole list gets new numbers when a gap is used up
- **E** `redis-015`: items stand in blocks of up to 64; each block has a number with gaps, and each item its place in the block
- **F**: no numbers; the list is walked from A until B or the end is found

## Go straight to

- size: a few hundred items: **D**. Gain over A 1.33-17x, B 1.29-7.6x, C 1.37-7.8x, E 2.4-15x, F 37-147x.
- size: thousands of items and more; order: new items come anywhere: **D**. Gain over A 1.07-2.1x, B 1.13-2.1x, C 0.94-1.37x, E 8.1-12x.
- size: thousands of items; order: new items come inside the list, always behind the same item or behind the last new one: **E** (`redis-015`). Gain over A 25-96x, B 4.2-6.1x, C 4.2-6.2x, D 4.9-16x.
- size: thousands of items; order: new items come at a few places: **D**. Gain over A 7.6-7.7x, B 1.34-1.38x, C 1.38-1.39x, E 1.25x.
- size: hundreds of thousands of items; order: new items come inside the list, at a few places or one behind the other: **E** (`redis-015`). Gain over B 10-24x, C 10-24x, D 23-83x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.07-18x.

## Notes

- See the path `rank-in-an-ordered-set` if the rank itself is wanted.
- Four questions were asked for each new item; with more questions the cost of an insertion weighs less.
- A single insertion into A can take as long as the whole list, and one into B, C or D when all numbers are given anew.
- New items only at the end of the list were not measured. There A, B and C just count on, while D as written halves its last gap each time and must number all anew again and again: give an item at the end a fixed step instead.
- A was left out with hundreds of thousands of items at a few places, because it takes far too long.
