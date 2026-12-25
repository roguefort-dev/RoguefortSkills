# Append to a packed list of ids

Problem: Add ids at the end of a sorted list that is kept as steps in groups of seven bits.

Search words: varint, posting list

## Versions

- **A**: the last id is found by unpacking the whole list; then the step is appended
- **B** `postgresql-019`: the last id is kept beside the list; the step is appended at once

## Go straight to

- size: any: **B** (`postgresql-019`). Gain over A 12-2100x.

## Notes

- See the path `sorted-ids-in-few-bytes` to choose the form of the list.
- B is as fast as an append to a plain array of ids.
- When ids are removed from the end, set the kept id again.
