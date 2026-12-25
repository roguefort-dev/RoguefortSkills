# Ids in any of many lists

Problem: Visit every id that stands in at least one of many sorted lists, once and in rising order.

Search words: union, disjunction, k-way merge

## Versions

- **A**: a heap of the lists by their next id; the smallest is taken out and put back with its following id
- **B**: for each id, the heads of all lists are compared
- **C** `rocksdb-006`: the same heap, but the top is changed in place and sinks
- **D**: all lists are written one behind the other, sorted, and repeats are removed
- **E** `tantivy-006`: for one window of 4,096 ids after the other, each list sets its bits in a small bitmap, which is then read
- **F** `tantivy-006`: the same, but a heap of the lists leads to the next window that has an id, and only lists with ids in it are asked
- **G** `tantivy-009`: each list sets its bits in one bitmap over all ids, which is then read

## Go straight to

- shape: the ids of each list are spread over the whole range: **G** (`tantivy-009`). Gain over A 1.33-21x, B 1.10-8.2x, C 1.04-16x, D 1.35-14x, E 0.92-2.1x, F 1.07-3.7x.
- shape: hundreds of lists, each with its ids in one small place: **F** (`tantivy-006`). Gain over A 11-13x, C 1.25-1.40x, D 5.3-6.3x, E 5.5x, G 6.5-7.0x.
- Anything else: **G** (`tantivy-009`), the best over all measured cases without special needs. Gain over A 1.33-21x.

## Notes

- See the path `ids-counted-in-any-list` if only the number of ids is wanted.
- See the path `next-id-in-any-list-after-jumps` if the consumer jumps far ahead each time.
- See the path `hits-counted-by-a-consumer` if the walk hands its hits to a general consumer that only counts them.
- G needs one bit for every possible id, and gives the first id only after all lists were read. If the consumer may stop early, take E or F.
- A, B and C use the largest 32-bit number as a mark, and in E and F the end of the last window overflows close to it. Ids that large need 64-bit numbers.
