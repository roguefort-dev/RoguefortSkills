# Ids counted in any list

Problem: Count the ids that stand in at least one of 8 sorted lists.

Search words: union, disjunction, cardinality

## Versions

- **A** `rocksdb-006`: a heap of the lists, whose top is changed in place; one step for each different id
- **B**: all lists are written one behind the other and sorted, and repeats are removed
- **C** `tantivy-006` + `nats-024`: windows of 1,024 ids in a small bitmap; the set bits of each word are counted
- **D** `tantivy-009` + `nats-024`: one bitmap over all ids, then its set bits are counted

## Go straight to

- size: any: **D** (`tantivy-009` + `nats-024`). Gain over A 2.7-22x, B 2.8-28x, C 1.12-2.9x.

## Notes

- See the path `ids-in-any-of-many-lists` if the ids themselves are wanted.
- See the path `hits-counted-by-a-consumer` if the walk over the lists hands its hits to a general consumer.
- See the path `next-id-in-any-list-after-jumps` if single ids are wanted, one after each target.
- D needs one bit for every possible id.
- A uses the largest 32-bit number as a mark, and in C the end of the last window overflows close to it. Ids that large need 64-bit numbers.
