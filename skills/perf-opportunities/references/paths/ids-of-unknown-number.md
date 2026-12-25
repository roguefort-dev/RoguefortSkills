# Ids of unknown number

Problem: Gather the ids of several sorted lists into one sorted list without repeats, when nobody knows how many there will be.

Search words: union, roaring

## Versions

- **A**: one bit for every possible id; all words are read at the end
- **B**: all ids appended to one list, which is sorted by comparisons and freed from repeats
- **C**: all ids appended to one list, which is sorted by digits of 8 bits
- **D** `lucene-101`: appended to a list; when it holds more than one in 128 of the possible ids, it is poured into bits and the rest goes there
- **E** `tantivy-073`: a hash set, which changes to bits above one in 32 of the possible ids
- **F** `tantivy-073` + `croaring-013`: the same hash set, but it changes to bits already above one in 512
- **G** `croaring-001`: the possible ids cut into ranges of 65,536, each with a short list or with bits of its own
- **H** `ares-071`: a hash table from the number of a word to its 64 bits; the words are sorted at the end

## Go straight to

- rate: fewer than about one in 150 of the possible ids found: **C**. Gain over A 1.15-2630x, B 0.82-2.7x, D 1.01-1.17x, E 4.2-11x, F 2.2-10x, G 1.62-25x, H 4.6-23x. Slower than B in "10000000 possible ids, 100 found, ns per id" (compiled for plain x86-64).
- rate: one in 20 of the possible ids found, or more: **A**. Gain over B 3.0-14x, C 1.60-7.4x, D 0.99-1.09x, E 1.44-4.0x, F 0.97-1.18x, G 1.37-3.5x, H 3.2-5.7x.
- Anything else: **D** (`lucene-101`), the best over all measured cases without special needs. Gain over A 0.91-2601x.

## Notes

- See the path `ids-of-a-few-lists-without-repeats` if there are only a few short lists and the order of arrival must stay.
- See the path `deleted-rows-out-of-matches` if the ids are not joined but taken away from a set that is one bit for each row.
- See the path `distinct-values-of-many-lists` if the lists are not sorted, or if the numbers have no upper bound.
- If the share is not known before, take D: it is close to the best on both sides of the change.
- At the change D counts ids with their repeats, E and F without them; that moves the moment of the change, not the result.
- G needs each list sorted; the others also take lists in any order.
