# Scored lists joined in order

Problem: Join lists of members with scores: add up the scores of each member and give the members in order of their score.

Search words: sorted set, union, redis

## Versions

- **A**: each member stands in an ordered tree and is moved there when its score grows
- **B** `redis-009`: the scores are added up in a hash table; its entries are sorted once at the end. Not if the order must be right while lists are still being added.
- **C**: all entries are sorted by member, equal ones are added up, and the rest is sorted by score. Not if the order must be right while lists are still being added.
- **D** `redis-009` + `redis-012`: the hash table, then the smallest entries are split off, and only those are sorted. Not if the order must be right while lists are still being added.

## Go straight to

- use: the whole list is wanted: **B** (`redis-009`). Gain over A 3.2-42x, C 1.39-8.0x.
  - If the order must be right while lists are still being added: **A**.
- use: only the first 10 are wanted: **D** (`redis-009` + `redis-012`). Gain over A 13-44x, B 1.06-5.1x, C 7.3-9.2x.
  - If the order must be right while lists are still being added: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `best-n-of-many-values` if the scores are ready and only the best are wanted.
- See the path `page-out-of-a-sorted-list` if the wanted part begins further on.
- The hash table was made for as many entries as all lists have together. If nearly all lists share their members, most of it stays empty.
- Scores were whole numbers. With real numbers the order in which they are added changes the last digits.
