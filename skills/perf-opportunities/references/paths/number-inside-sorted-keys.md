# Number inside sorted keys

Problem: Write a number, in groups of 7 bits, into keys that are stored sorted and share their beginnings.

Search words: sort key, varint, order preserving

## Versions

- **A**: the lowest 7 bits first
- **B** `lucene-152`: the highest bits first

## Go straight to

- size: any; shape: neighbouring keys have numbers close to each other (fewest bytes per word): **B** (`lucene-152`). Gain over A 1.04-2.5x.

## Notes

- See the path `dictionary-with-shared-endings` for the form in which the sorted keys are stored.
- The more keys there are, the closer their numbers and the larger the gain; for a few thousand keys it is small.
- Reader and writer must change together.
- Not exactly the same result: within the order of the keys: with the high bits first, numbers of the same length also stand in their order.
