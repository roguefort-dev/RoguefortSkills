# Dead entries in lists without order

Problem: Take a few dead entries out of lists whose order does not matter.

Search words: swap-remove, erase, unordered, compact, linked list

## Versions

- **A**: each dead entry is searched in the list of its owner and cut out, and the rest moves up
- **B** `aeron-006`: each one is searched, and the last entry of the list goes into the gap

## Go straight to

- rate: a few dead entries in all, or about 1%: **B** (`aeron-006`). Gain over A 1.14-2.1x.

## Notes

- See the path `dead-entries-in-many-lists` if 20% or more are dead, if about 1% are dead in lists of thousands of entries, or if the order counts.
- If a loop goes over the list at the same time, look at the entry that came into the gap as well.
- Not exactly the same result: within the order: the last entry of a list takes the place of the dead one.
