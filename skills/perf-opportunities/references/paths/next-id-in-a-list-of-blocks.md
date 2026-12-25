# Next id in a list of blocks

Problem: Move forward in a long sorted list of numbers, stored in blocks, to the first number that is not below a target.

Search words: galloping, skip list, block max, posting list, advance

## Versions

- **A**: a table apart from the blocks holds the last number of each block; it is read entry after entry
- **B** `croaring-003`: the same table, but it is searched with doubled steps
- **C** `lucene-132`: the last number and the length stand directly in front of each block, so the walk goes from block to block. Needs a storage order of its own.
- **D** `lucene-132`: the same, and one more such entry in front of each group of 32 blocks. Needs a storage order of its own.

## Go straight to

- order: the target is less than one block ahead: **C** (`lucene-132`). Gain over A 1.16-1.29x, B 1.19-1.34x, D 0.99-1.02x.
  - If the storage order is given: **A**. Gain over B 0.97-1.04x.
- order: the target is a few blocks ahead: **A**. Gain over B 0.93-1.05x, C 1.18-1.42x, D 1.08-1.42x.
- order: the target is hundreds of blocks ahead: **B** (`croaring-003`). Gain over A 5.0x, C 55-58x, D 2.3x.
- Anything else: **B** (`croaring-003`), the best over all measured cases without special needs. Gain over A 0.95-5.0x.

## Notes

- The targets must rise from question to question.
- Test for the end of the list, or put an end mark behind the last block that is larger than every target.
