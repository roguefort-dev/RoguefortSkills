# Many strings in a text

Problem: Report every place in a text where one of a set of strings ends.

Search words: aho-corasick, multi-pattern, teddy, automaton

## Versions

- **A**: all strings are compared at each place
- **B**: a table for the last two bytes gives the strings to compare
- **C** `vectorscan-010`: the same table, but each string is filed under two pairs, so only every second place is looked at. Not if a string may be shorter than three bytes.
- **D** `vectorscan-001`: 8 buckets of strings; a table for each byte tells which buckets it rules out at each distance, joined with shift and OR
- **E** `vectorscan-001`: the same, but the key is a byte and half of the next one
- **F** `vectorscan-001` + `vectorscan-002`: shift and OR with a byte as key; a hash of the last bytes under a mask finds the string
- **G** `vectorscan-001` + `vectorscan-002`: shift and OR with the wider key; a hash of the last bytes under a mask finds the string
- **H** `vectorscan-084`: 16-entry tables for the halves of the first three bytes, looked up with byte shuffles for 16 places at once. Not if a string may be shorter than three bytes. Not if the processor has no byte shuffle (SSSE3).
- **I** `vectorscan-040` + `re2-023`: one state machine for all strings, one step for each byte. Takes more memory.
- **J** `vectorscan-040` + `vectorscan-006`: the state machine knows only the last 8 bytes of each string; the rest is compared. Takes more memory.
- **K** `vectorscan-011` + `vectorscan-084` + `vectorscan-001` + `vectorscan-002`: the number of strings chooses: first and last byte for one, 16-entry tables up to 16, shift and OR with a byte as key up to 48, with the wider key beyond. Not if a string may be shorter than three bytes. Not if the processor has no byte shuffle (SSSE3).
- **L** `memchr-001`: one string only: its first and its last byte are compared at 16 places at once

## Go straight to

- size: 1 string: **L** (`memchr-001`). Gain over A 12-30x, B 5.4-17x, C 3.6-9.0x, D 6.9-21x, E 8.9-28x, F 4.3-12x, G 6.5-23x, H 1.50-2.2x, I 14-50x, J 14-48x, K 1.00-1.01x.
- size: about 8 strings: **H** (`vectorscan-084`). Gain over A 19-59x, B 2.4-7.5x, C 1.85-4.8x, D 2.4-9.7x, E 3.1-12x, F 1.77-5.4x, G 2.5-11x, I 4.5-23x, J 4.7-22x, K 0.99-1.01x.
  - If a string may be shorter than three bytes: **F** (`vectorscan-001` + `vectorscan-002`). Gain over A 9.9-16x, B 1.33-1.74x, D 1.38-1.79x, E 1.74-2.3x, G 1.41-1.96x, I 2.5-4.2x, J 2.7-4.3x.
- size: about 64 strings; shape: text: **G** (`vectorscan-001` + `vectorscan-002`). Gain over A 29-57x, B 1.86-3.0x, C 1.86-2.8x, D 2.2-3.0x, E 1.21-1.63x, F 0.98-1.38x, H 5.7-11x, I 1.32-2.4x, J 1.40-2.5x, K 1.00-1.04x.
- size: about 24 to 64 strings; shape: random bytes: **H** (`vectorscan-084`). Gain over A 121-317x, B 5.6-7.4x, C 3.2-4.2x, D 6.7-9.2x, E 8.8-12x, F 3.9-5.3x, G 6.7-9.9x, I 16-22x, J 17-21x, K 4.4-8.8x.
  - If a string may be shorter than three bytes: **F** (`vectorscan-001` + `vectorscan-002`). Gain over A 28-69x, B 1.40-1.41x, D 1.71-1.75x, E 2.2-2.3x, G 1.69-1.92x, I 4.1-4.2x, J 4.0-4.3x.
- size: about 64 strings; shape: long runs of the same byte: **C** (`vectorscan-010`). Gain over A 112x, B 1.88-1.92x, D 2.6x, E 3.3-3.4x, F 1.51x, G 2.5-2.8x, H 20x, I 6.2-6.3x, J 6.0-6.5x, K 2.5-2.8x.
  - If a string may be shorter than three bytes: **F** (`vectorscan-001` + `vectorscan-002`). Gain over A 75x, B 1.24-1.27x, D 1.71-1.74x, E 2.2-2.3x, G 1.65-1.86x, I 4.1-4.2x, J 4.0-4.3x.
- size: 1,000 strings of up to about 12 bytes; shape: text: **I** (`vectorscan-040` + `re2-023`). Gain over A 288x, B 6.4-6.7x, C 6.2-6.6x, D 125-144x, E 32-34x, F 1.17-1.29x, G 1.05-1.26x, H 123-142x, J 1.00-1.05x, K 1.08-1.24x.
  - If memory is tight: **G** (`vectorscan-001` + `vectorscan-002`). Gain over A 229-238x, B 5.3-6.0x, C 5.3-5.9x, D 113-120x, E 27-30x, F 1.02-1.11x, H 104-123x, K 0.99-1.02x.
- size: 1,000 strings; shape: random bytes: **F** (`vectorscan-001` + `vectorscan-002`). Gain over B 1.74-1.75x, C 1.08x, D 1.82-1.88x, E 2.2-2.3x, G 1.64-1.94x, H 1.93-1.94x, I 4.1-4.2x, J 4.1-4.3x, K 1.65-1.87x.
- size: 1,000 strings of 30 bytes or more: **I** (`vectorscan-040` + `re2-023`). Gain over A 186-187x, B 3.1-3.3x, C 2.8-3.0x, D 81-89x, E 29-31x, F 1.28-1.44x, G 1.30-1.53x, H 54-62x, J 1.16-1.22x, K 1.30-1.53x.
  - If memory is tight: **F** (`vectorscan-001` + `vectorscan-002`). Gain over A 130-131x, B 2.3-2.5x, C 2.0-2.3x, D 56-68x, E 20-24x, G 1.02-1.08x, H 38-49x, K 1.02-1.08x.
- size: 1,000 strings of 30 bytes or more; use: a small table counts (fewest KB): **J** (`vectorscan-040` + `vectorscan-006`). Gain over I 6.8x.
- size: about 24 strings; shape: text: **F** (`vectorscan-001` + `vectorscan-002`). Gain over A 29-40x, B 2.3-3.0x, C 1.97-2.5x, D 1.48-1.73x, E 1.82-2.2x, G 1.41-1.87x, H 2.4-3.1x, I 2.8-4.0x, J 2.8-4.1x, K 1.00-1.01x.
- Anything else: **F** (`vectorscan-001` + `vectorscan-002`), the best over all measured cases without special needs. Gain over A 2.6-225x.

## Notes

- See the path `strings-shared-out-among-buckets` if a filter with eight buckets is used and lets too many places pass.
- See the path `strings-that-end-alike` if some of the strings are the ends of others.
- See the path `candidates-whose-answer-is-not-needed` if the filter exists, and only its candidates are checked.
- See the path `candidates-compared-with-a-bucket` if a filter names the places and the buckets already.
- See the path `runs-of-one-byte-in-a-scan` if the text has long runs of one byte, and the scan does the same work at each place of them.
- See the path `one-machine-from-many-strings` if a state machine is settled, and the time to build it counts.
- The table for the last two bytes needs strings of two bytes or more.
- How often the first three bytes of a string occur in the text counts as much as the number of strings: on text the 16-entry tables lead up to about 16 strings, on random bytes with 128 too.
- Not exactly the same result: within the order of the reports.
