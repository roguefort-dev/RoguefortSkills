# Short tags to values

Problem: Find the value of a tag of 2 to 8 letters in a table of known tags.

Search words: hash table, perfect hash, exif

## Versions

- **A**: a general binary search over texts, with a call through a pointer for each comparison; it stops when it meets the tag
- **B** `pebble-099`: the same search with the comparison compiled in line, without the call
- **C**: the binary search of the standard library, also with the comparison in line; it takes all steps, also after it has met the tag
- **D** `croaring-054`: each tag is one 64-bit number, filled up with zeros; binary search over numbers
- **E** `haproxy-009` + `croaring-054`: numbers again, with a table for each length up to 3 and one for all longer tags
- **F** `duckdb-094` + `haproxy-009` + `croaring-054`: the last tag is compared first, then the tables by length are searched
- **G** `haproxy-009` + `croaring-054`: a hash table whose multiplier was chosen for these tags, so that hardly any share a place. Not if tags can be added while the program runs.
- **H** `ripgrep-031` + `haproxy-009` + `croaring-054`: the same, after a test whether any known tag has this length. Not if tags can be added while the program runs.

## Go straight to

- hits: all tags are known, and they change from one to the next: **G** (`haproxy-009` + `croaring-054`). Gain over A 7.8-17x, B 7.7-17x, C 9.7-19x, D 4.5-8.8x, E 4.6-8.4x, F 5.1-9.0x, H 0.98-1.02x.
  - If tags can be added while the program runs: **D** (`croaring-054`). Gain over A 1.72-1.94x, B 1.70-1.89x, C 2.1-2.2x, E 0.95-1.01x, F 1.01-1.17x.
- hits: half of the tags or all are unknown: **H** (`ripgrep-031` + `haproxy-009` + `croaring-054`). Gain over A 5.6-13x, B 5.5-13x, C 6.4-13x, D 3.5-6.4x, E 1.43-5.0x, F 1.65-5.3x, G 1.04-1.16x.
  - If tags can be added while the program runs: **E** (`haproxy-009` + `croaring-054`). Gain over A 2.3-4.3x, B 2.3-4.2x, C 2.5-4.6x, D 1.19-2.6x, F 1.02-1.18x.
- order: the same tag comes many times in a row: **G** (`haproxy-009` + `croaring-054`). Gain over A 7.8-15x, B 7.1-15x, C 12-25x, D 2.5-4.9x, E 2.1-4.6x, F 2.1-2.5x, H 1.02-1.06x.
  - If tags can be added while the program runs: **F** (`duckdb-094` + `haproxy-009` + `croaring-054`). Gain over A 3.7-6.1x, B 3.4-6.0x, C 6.0-10x, D 1.20-1.98x, E 1.01-1.83x.
- Anything else: **E** (`haproxy-009` + `croaring-054`), the best over all measured cases without special needs. Gain over A 1.70-4.3x.

## Notes

- See the path `fixed-set-of-texts-asked-often` if the texts can be longer than 8 bytes.
- See the path `few-fields-by-name` if the names of one request are taken in and only a few are asked for.
- D to H hold for tags of up to 8 bytes without zero bytes. A longer text must be refused before it is loaded.
- B gained little: the comparison of two texts costs much more than the call. C was slower than A, because it takes all steps in every search.
- The test for the length in H only helps if many texts have a length that no tag has.
- Choosing the multiplier was not timed. If strangers choose the tags of the table, choose it again for each table.
