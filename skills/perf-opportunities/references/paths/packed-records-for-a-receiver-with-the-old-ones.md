# Packed records for a receiver with the old ones

Problem: Send a choice of packed records, some stored as a difference to another record, to a receiver that already has the others.

Search words: packfile, git, zero-copy

## Versions

- **A**: each record is unpacked and packed again
- **B** `pebble-158`: the packed bytes of each record are copied, differences too, and only the head is made anew
- **C** `pebble-158` + `fmt-008`: neighbours whose heads stay right are copied together in one piece

## Go straight to

- rate: half of the records are sent, chosen at random: **B** (`pebble-158`). Gain over A 63-74x, C 1.13-1.14x.

## Notes

- See the path `records-copied-into-a-new-file` if the new file must be complete by itself.
- Be sure that the receiver has the base of each difference, or send that record in full.
- If the write call takes a list of pieces, hand it pieces of the old file and the new heads without a copy (`velox-031`). Making this list took nearly no time; the sending was not timed.
