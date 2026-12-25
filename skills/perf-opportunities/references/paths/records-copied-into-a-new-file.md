# Records copied into a new file

Problem: Write a new file with a choice of the packed records of an old file; some records refer to an earlier one by its distance.

Search words: packfile, git, verbatim copy

## Versions

- **A**: each record is unpacked and packed again
- **B** `pebble-158`: the packed bytes of each record are copied; only its head with the distance is made anew
- **C** `pebble-158` + `fmt-008`: neighbours whose heads stay right are copied together in one piece

## Go straight to

- rate: every record is wanted: **B** (`pebble-158`). Gain over A 105-110x, C 1.02-1.06x.
- rate: half of the records are left out, at random: **B** (`pebble-158`). Gain over A 5.0-5.5x, C 1.00-1.01x.
- rate: about 1 record in 100 is left out: **C** (`pebble-158` + `fmt-008`). Gain over A 75-91x, B 1.06-1.26x.
- Anything else: **B** (`pebble-158`), the best over all measured cases without special needs. Gain over A 5.0-110x.

## Notes

- See the path `packed-records-for-a-receiver-with-the-old-ones` if the receiver has the records that are left out.
- A record whose base is left out must be packed in full in every version; with half of the records gone, this is most of the time.
- If the write call takes a list of pieces, hand it pieces of the old file and the new heads without a copy (`velox-031`). Making this list took nearly no time; the sending was not timed.
- Records that are copied keep their old packing, good or bad, and errors in them: check their check sums on the way.
