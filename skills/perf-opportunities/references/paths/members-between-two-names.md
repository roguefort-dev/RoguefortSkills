# Members between two names

Problem: Count the members of an ordered set (a skip list with counts at its links) between two names.

Search words: rank, order statistics

## Versions

- **A**: the first member is searched, then the list is walked until the last one
- **B** `redis-005`: the first and the last member are searched, then each is searched again for its rank
- **C** `redis-005`: the first and the last member are searched, then the rank of each is found from its node on
- **D** `redis-005`: each end is searched once, and the counts of the links on the way are added up: that is the rank

## Go straight to

- size: about 10 members between the names: **A**. Gain over B 1.60-2.9x, C 1.67-2.0x, D 1.14-1.40x.
- size: a large part of all members between the names: **D** (`redis-005`). Gain over B 1.32-2.0x, C 1.29-1.55x.
- Anything else: **D** (`redis-005`), the best over all measured cases without special needs. Gain over A 0.72-0.87x. Slower than A in "1000 members, count between two names, 10 members" (compiled with AVX-512).

## Notes

- See the path `rank-of-an-item-you-hold` if the rank of one member is wanted.
- Counted are the members from the lower name up to, but without, the upper one. The versions that search both members first need a member at or behind the upper name: test for the end of the list.
