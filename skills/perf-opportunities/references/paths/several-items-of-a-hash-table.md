# Several items of a hash table

Problem: Pick several different random items from a hash table.

Search words: sampling, reservoir, distinct, without replacement

## Versions

- **A** `valkey-004`: one item after the other, each from new random buckets; items that were drawn before are thrown away with the help of a set
- **B** `redis-013`: from a random bucket on, the items are taken in the order of the table until there are enough. Not if items that lie next to each other in the table must not come together.

## Go straight to

- size: any: **B** (`redis-013`). Gain over A 1.38-23x.
  - If items that lie next to each other in the table must not come together: **A** (`valkey-004`).

## Notes

- See the path `random-item-of-a-hash-table` if one item is wanted.
- See the path `few-items-chosen-from-many` if the items have numbers from 0 to n - 1, as in an array.
- Single draws give up after a number of tries and may return fewer items; if nearly all items are wanted, copy them all and shuffle. They run for ever in an empty table: test the number of items first.
- Not exactly the same result: within the choice of the items; neither version gives every item exactly the same chance.
